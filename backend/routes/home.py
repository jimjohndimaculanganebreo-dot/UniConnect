from flask import Blueprint, render_template, session, redirect, url_for, request, flash, jsonify
from backend.database.base import Session
from backend.database.organizations import Event, Organization, Announcement
from backend.database.notifications import Notification
from backend.database.user import User
from backend.database.membership import Membership
from sqlalchemy import desc
from datetime import datetime

home_bp = Blueprint('home', __name__)


# ---------------- NOTIFICATION HELPERS ----------------

def notify_user(db_session, user_id, content):
    new_notification = Notification(
        UserID=user_id,
        Content=content,
        IsRead=False
    )
    db_session.add(new_notification)


def notify_org_members(db_session, org_id, content):
    active_members = db_session.query(Membership).filter_by(
        OrgID=org_id,
        Status='Active'
    ).all()

    for member in active_members:
        notify_user(db_session, member.UserID, content)


# ---------------- HOME ----------------

@home_bp.route("/home")
def home_page():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        orgs = db_session.query(Organization).all()

        anns = db_session.query(Announcement).order_by(
            desc(Announcement.AnnouncementDate)
        ).limit(10).all()

        all_events = db_session.query(Event).join(Organization).all()
        calendar_events = []

        for e in all_events:
            calendar_events.append({
                'id': e.EventID,
                'title': f"[{e.organization.OrgName}] {e.EventTitle}",
                'start': e.EventDate.isoformat(),
                'url': url_for('home.org_details', org_id=e.OrgID),
                'backgroundColor': '#b71c1c',
                'borderColor': '#FFD700',
                'allDay': True
            })

        unread = db_session.query(Notification).filter_by(
            UserID=session['user_id'],
            IsRead=False
        ).count()

        notifs = db_session.query(Notification).filter_by(
            UserID=session['user_id']
        ).order_by(
            desc(Notification.CreatedAt)
        ).limit(5).all()

        return render_template(
            "home.html",
            organizations=orgs,
            global_announcements=anns,
            calendar_events=calendar_events,
            unread_count=unread,
            notifications=notifs
        )

    finally:
        db_session.close()


# ---------------- ORG DETAILS ----------------

@home_bp.route("/org_details/<int:org_id>")
def org_details(org_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        org = db_session.query(Organization).get(org_id)

        if not org:
            return redirect(url_for('home.home_page'))

        user = db_session.query(User).get(session['user_id'])

        announcements = db_session.query(Announcement).filter_by(
            OrgID=org_id
        ).order_by(
            desc(Announcement.AnnouncementDate)
        ).all()

        my_membership = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=org_id
        ).first()

        is_staff = session.get('is_global_staff') == 1
        is_admin = my_membership and my_membership.Role in ['President', 'Officer']

        return render_template(
            "org_details.html",
            org=org,
            user=user,
            announcements=announcements,
            my_membership=my_membership,
            is_staff=is_staff,
            is_admin=is_admin
        )

    finally:
        db_session.close()

@home_bp.route("/profile")
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        user = db_session.query(User).get(session['user_id'])

        is_staff = session.get('is_global_staff') == 1

        mems = db_session.query(Membership).filter_by(
            UserID=user.UserID
        ).all()

        return render_template(
            "profile.html",
            user=user,
            memberships=mems,
            is_staff=is_staff
        )

    finally:
        db_session.close()


@home_bp.route("/post_announcement/<int:org_id>", methods=['POST'])
def post_announcement(org_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        is_staff = session.get('is_global_staff') == 1

        membership = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=org_id
        ).first()

        if not (is_staff or (membership and membership.Role in ['President', 'Officer'])):
            flash("You do not have permission to post here.", "error")
            return redirect(url_for('home.org_details', org_id=org_id))

        title = request.form.get('title')
        content = request.form.get('content')

        if title and content:
            new_ann = Announcement(
                OrgID=org_id,
                AnnouncementTitle=title,
                AnnouncementContent=content,
                AnnouncementDate=datetime.now()
            )

            db_session.add(new_ann)
            db_session.flush()

            org = db_session.query(Organization).get(org_id)

            notify_org_members(
                db_session,
                org_id,
                f"New announcement from {org.OrgName}: {title}"
            )

            db_session.commit()
            flash("Announcement posted successfully!", "success")

        return redirect(url_for('home.org_details', org_id=org_id))

    finally:
        db_session.close()


@home_bp.route("/manage_org/<int:org_id>")
def manage_org_dashboard(org_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        is_staff = session.get('is_global_staff') == 1

        my_mem = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=org_id
        ).first()

        is_authorized = is_staff or (
            my_mem and my_mem.Role in ['President', 'Officer']
        )

        if not is_authorized:
            flash("Unauthorized access.")
            return redirect(url_for('home.org_details', org_id=org_id))

        org = db_session.query(Organization).get(org_id)

        memberships = db_session.query(Membership).filter_by(
            OrgID=org_id
        ).all()

        return render_template(
            "manage_org.html",
            org=org,
            memberships=memberships,
            is_staff=is_staff
        )

    finally:
        db_session.close()


# ---------------- MEMBERSHIP ----------------

@home_bp.route("/apply_membership/<int:org_id>", methods=['POST'])
def apply_membership(org_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        existing = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=org_id
        ).first()

        if not existing:
            new_m = Membership(
                UserID=session['user_id'],
                OrgID=org_id,
                Status='Pending',
                Role='Member',
                Submission=request.form.get('submission_data')
            )

            db_session.add(new_m)
            db_session.commit()

            flash("Application submitted!", "success")

        return redirect(url_for('home.org_details', org_id=org_id))

    finally:
        db_session.close()


@home_bp.route("/approve_membership/<int:m_id>")
def approve_membership(m_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        membership = db_session.query(Membership).get(m_id)

        if not membership:
            flash("Membership not found.", "error")
            return redirect(url_for('home.home_page'))

        is_staff = session.get('is_global_staff') == 1

        my_mem = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=membership.OrgID
        ).first()

        if is_staff or (my_mem and my_mem.Role in ['President', 'Officer']):
            membership.Status = 'Active'

            org = db_session.query(Organization).get(membership.OrgID)

            notify_user(
                db_session,
                membership.UserID,
                f"Approved in {org.OrgName}"
            )

            db_session.commit()

        return redirect(url_for('home.manage_org_dashboard', org_id=membership.OrgID))

    finally:
        db_session.close()


@home_bp.route("/reject_membership/<int:m_id>")
def reject_membership(m_id):
    db_session = Session()
    try:
        membership = db_session.query(Membership).get(m_id)
        if membership:
            org_id = membership.OrgID
            db_session.delete(membership)
            db_session.commit()
            return redirect(url_for('home.manage_org_dashboard', org_id=org_id))
        return redirect(url_for('home.home_page'))
    finally:
        db_session.close()


# ---------------- ✅ KICK MEMBER ----------------

@home_bp.route("/kick_member/<int:m_id>")
def kick_member(m_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        membership = db_session.query(Membership).get(m_id)

        if not membership:
            flash("Member not found.", "error")
            return redirect(url_for('home.home_page'))

        org_id = membership.OrgID

        my_mem = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=org_id
        ).first()

        is_staff = session.get('is_global_staff') == 1
        is_admin = my_mem and my_mem.Role in ['President', 'Officer']

        if not (is_staff or is_admin):
            flash("Unauthorized.", "error")
            return redirect(url_for('home.manage_org_dashboard', org_id=org_id))

        if membership.UserID == session['user_id']:
            flash("You can't remove yourself.", "error")
            return redirect(url_for('home.manage_org_dashboard', org_id=org_id))

        org = db_session.query(Organization).get(org_id)

        notify_user(
            db_session,
            membership.UserID,
            f"You were removed from {org.OrgName}"
        )

        db_session.delete(membership)
        db_session.commit()

        flash("Member removed.", "success")

        return redirect(url_for('home.manage_org_dashboard', org_id=org_id))

    finally:
        db_session.close()
        
@home_bp.route("/create_event/<int:org_id>", methods=['POST'])
def create_event(org_id):
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    db_session = Session()
    try:
        is_staff = session.get('is_global_staff') == 1

        membership = db_session.query(Membership).filter_by(
            UserID=session['user_id'],
            OrgID=org_id
        ).first()

        if not (is_staff or (membership and membership.Role in ['President', 'Officer'])):
            flash("Unauthorized to create events.", "error")
            return redirect(url_for('home.org_details', org_id=org_id))

        title = request.form.get('event_title')
        date_str = request.form.get('event_date')
        desc = request.form.get('event_desc')

        if title and date_str:
            new_event = Event(
                OrgID=org_id,
                EventTitle=title,
                EventDescription=desc,
                EventDate=datetime.strptime(date_str, '%Y-%m-%d').date()
            )

            db_session.add(new_event)
            db_session.flush()

            org = db_session.query(Organization).get(org_id)

            notify_org_members(
                db_session,
                org_id,
                f"New event scheduled by {org.OrgName}: {title} on {date_str}"
            )

            db_session.commit()

            flash("Event scheduled successfully!", "success")

        return redirect(url_for('home.org_details', org_id=org_id))

    finally:
        db_session.close()


@home_bp.route("/api/calendar-events")
def get_calendar_events():
    db_session = Session()
    try:
        events_query = db_session.query(Event).join(Organization).all()

        events_list = []

        for e in events_query:
            events_list.append({
                'id': e.EventID,
                'title': f"[{e.organization.OrgName}] {e.EventTitle}",
                'start': e.EventDate.isoformat(),
                'url': url_for('home.org_details', org_id=e.OrgID),
                'backgroundColor': '#b71c1c',
                'borderColor': '#FFD700',
                'allDay': True
            })

        return jsonify(events_list)

    finally:
        db_session.close()


@home_bp.route("/mark_notifications_read", methods=["POST"])
def mark_notifications_read():
    if 'user_id' not in session:
        return jsonify({"success": False}), 401

    db_session = Session()
    try:
        db_session.query(Notification).filter_by(
            UserID=session['user_id'],
            IsRead=False
        ).update({"IsRead": True})

        db_session.commit()

        return jsonify({"success": True})

    finally:
        db_session.close()