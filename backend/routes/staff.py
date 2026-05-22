import os
from flask import Blueprint, render_template, request, session, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
from backend.database.base import Session
from backend.database.organizations import Organization
from backend.database.user import User
from backend.database.membership import Membership

staff_bp = Blueprint('staff', __name__, url_prefix='/staff')


@staff_bp.route('/manage_bsu_orgs')
def manage_bsu_orgs():
    if int(session.get('is_global_staff', 0)) != 1:
        flash("Access denied.", "error")
        return redirect(url_for('home.home_page'))

    db_session = Session()
    try:
        orgs = db_session.query(Organization).all()
        return render_template('bsu_orgs.html', organizations=orgs)
    finally:
        db_session.close()


@staff_bp.route('/create_org', methods=['POST'])
def create_org():
    if int(session.get('is_global_staff', 0)) != 1:
        return redirect(url_for('home.home_page'))

    db_session = Session()
    try:
        org_name = request.form.get('org_name', '').strip()
        department = request.form.get('department', '').strip()
        description = request.form.get('description', '').strip()
        has_requirements = request.form.get('has_requirements', 'no')
        requirements = request.form.get('requirements', '').strip()
        logo_file = request.files.get('logo')

        if has_requirements == 'yes':
            requirements = requirements if requirements else "Submit required documents through a link."
        else:
            requirements = "N/A"

        logo_filename = 'default_logo.png'

        if logo_file and logo_file.filename and org_name:
            original_filename = secure_filename(logo_file.filename)
            file_ext = os.path.splitext(original_filename)[1].lower()

            if file_ext not in ['.png', '.jpg', '.jpeg']:
                flash("Logo must be PNG, JPG, or JPEG only.", "error")
                return redirect(url_for('staff.manage_bsu_orgs'))

            if file_ext == '.jpeg':
                file_ext = '.jpg'

            base_name = secure_filename(org_name.lower().replace(" ", "_"))
            logo_filename = f"{base_name}{file_ext}"

            upload_path = os.path.join(current_app.static_folder, 'uploads', 'logos')

            if not os.path.exists(upload_path):
                os.makedirs(upload_path)

            logo_file.save(os.path.join(upload_path, logo_filename))

        new_org = Organization(
            OrgName=org_name,
            Department=department,
            Description=description,
            Requirements=requirements,
            Logo=logo_filename
        )

        db_session.add(new_org)
        db_session.commit()

        flash(f"Organization '{org_name}' created successfully!", "success")

    except Exception as e:
        db_session.rollback()
        flash(f"Error creating organization: {str(e)}", "error")
    finally:
        db_session.close()

    return redirect(url_for('staff.manage_bsu_orgs'))


@staff_bp.route('/delete_org/<int:org_id>', methods=['POST'])
def delete_org(org_id):
    if int(session.get('is_global_staff', 0)) != 1:
        flash("Unauthorized action.", "error")
        return redirect(url_for('home.home_page'))

    db_session = Session()
    try:
        org = db_session.query(Organization).get(org_id)

        if org:
            if org.Logo and org.Logo != 'default_logo.png':
                logo_path = os.path.join(current_app.static_folder, 'uploads', 'logos', org.Logo)

                if os.path.exists(logo_path):
                    os.remove(logo_path)

            db_session.delete(org)
            db_session.commit()

            flash(f"Success: '{org.OrgName}' and all related data have been removed.", "success")
        else:
            flash("Error: Organization not found.", "error")

    except Exception as e:
        db_session.rollback()
        flash(f"System Error: {str(e)}", "error")
    finally:
        db_session.close()

    return redirect(url_for('staff.manage_bsu_orgs'))


@staff_bp.route('/manage_roles/<int:org_id>', methods=['GET', 'POST'])
def manage_roles(org_id):
    if session.get('is_global_staff') != 1:
        flash("Unauthorized: Staff access only.", "error")
        return redirect(url_for('home.home_page'))

    db_session = Session()
    try:
        org = db_session.query(Organization).get(org_id)
        memberships = db_session.query(Membership).filter_by(OrgID=org_id).all()

        if request.method == 'POST':
            m_id = request.form.get('membership_id')
            new_role = request.form.get('role')

            membership = db_session.query(Membership).get(m_id)

            if membership:
                membership.Role = new_role
                db_session.commit()
                flash(f"Role updated for {membership.user.FirstName}", "success")

            return redirect(url_for('staff.manage_roles', org_id=org_id))

        return render_template('manage_roles.html', org=org, memberships=memberships)

    finally:
        db_session.close()


@staff_bp.route('/update_role/<int:org_id>', methods=['POST'])
def update_member_role(org_id):
    if session.get('is_global_staff') != 1:
        flash("Only System Staff can modify roles.", "error")
        return redirect(url_for('home.home_page'))

    db_session = Session()
    try:
        m_id = request.form.get('membership_id')
        new_role = request.form.get('role')

        membership = db_session.query(Membership).get(m_id)

        if membership:
            membership.Role = new_role
            db_session.commit()
            flash("Role updated successfully!", "success")

        return redirect(url_for('home.manage_org_dashboard', org_id=org_id))

    finally:
        db_session.close()