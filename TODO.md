# UniConnect Fix: Login & Errors
Status: In Progress

## Steps from Plan
### 1. Fix profile route in backend/routes/home.py [TODO]
   - Pass user data and memberships to template
   - Add org_details route to prevent 404 from home.html links

### 2. Add error handler in backend/app.py [TODO]
   - Global @app.errorhandler(404, 500) etc.

### 3. Create missing staff templates [TODO]
   - frontend/templates/create_org.html
   - frontend/templates/manage_roles.html

### 4. Test & verify [TODO]
   - Delete uniconnect.db to fresh seed
   - python run.py
   - Login staff@uniconnect.com / staff123
   - Test /profile /home /staff/create_org

Current: Starting Step 1.

