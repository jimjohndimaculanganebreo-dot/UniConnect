-- Drop tables if they exist to start fresh (Optional)
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS announcements;
DROP TABLE IF EXISTS officer_roles;
DROP TABLE IF EXISTS memberships;
DROP TABLE IF EXISTS organizations;
DROP TABLE IF EXISTS users;

-- 1. Users Table
CREATE TABLE users (
    UserID INTEGER PRIMARY KEY AUTOINCREMENT,
    FirstName VARCHAR(50) NOT NULL,
    LastName VARCHAR(50) NOT NULL,
    Email VARCHAR(100) NOT NULL UNIQUE,
    Password VARCHAR(255) NOT NULL,
    Program VARCHAR(100),
    Department VARCHAR(50),
    IsGlobalStaff INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 1.1 Notifications Table
CREATE TABLE notifications (
    NotifID INTEGER PRIMARY KEY AUTOINCREMENT,
    UserID INTEGER NOT NULL,
    Content VARCHAR(255) NOT NULL,
    CreatedAt DATETIME DEFAULT CURRENT_TIMESTAMP,
    IsRead BOOLEAN DEFAULT 0,
    FOREIGN KEY (UserID) REFERENCES users(UserID) ON DELETE CASCADE
);

-- 2. Organizations Table
CREATE TABLE organizations (
    OrgID INTEGER PRIMARY KEY AUTOINCREMENT,
    OrgName VARCHAR(100) NOT NULL UNIQUE,
    Department VARCHAR(50),
    Description TEXT,
    Logo VARCHAR(255),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 3. Memberships Table (Joins Users and Organizations)
CREATE TABLE memberships (
    MembershipID INTEGER PRIMARY KEY AUTOINCREMENT,
    UserID INTEGER NOT NULL,
    OrgID INTEGER NOT NULL,
    OrgDescription TEXT,
    DateApproved DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (UserID) REFERENCES users (UserID) ON DELETE CASCADE,
    FOREIGN KEY (OrgID) REFERENCES organizations (OrgID) ON DELETE CASCADE
);

-- 4. Officer Roles Table
CREATE TABLE officer_roles (
    OfficerRoleID INTEGER PRIMARY KEY AUTOINCREMENT,
    MembershipID INTEGER NOT NULL,
    OrgID INTEGER NOT NULL,
    Status VARCHAR(20), -- e.g., 'Active', 'Pending'
    DateApplied DATE,
    RoleName VARCHAR(50),
    RoleStart DATE,
    RoleEnd DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (MembershipID) REFERENCES memberships (MembershipID) ON DELETE CASCADE,
    FOREIGN KEY (OrgID) REFERENCES organizations (OrgID) ON DELETE CASCADE
);

-- 5. Announcements Table
CREATE TABLE announcements (
    AnnouncementID INTEGER PRIMARY KEY AUTOINCREMENT,
    OrgID INTEGER NOT NULL,
    AnnouncementTitle VARCHAR(200) NOT NULL,
    AnnouncementContent TEXT NOT NULL,
    AnnouncementDate DATE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (OrgID) REFERENCES organizations (OrgID) ON DELETE CASCADE
);

-- 6. Events Table
CREATE TABLE events (
    EventID INTEGER PRIMARY KEY AUTOINCREMENT,
    OrgID INTEGER NOT NULL,
    EventTitle VARCHAR(200) NOT NULL,
    EventDescription TEXT,
    EventDate DATE,
    Location VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (OrgID) REFERENCES organizations (OrgID) ON DELETE CASCADE
);
