# Source inventory

This inventory is generated from current files. See the [guide](README.md) for user flows, side effects, and conventions.

Python sections show the first twelve distinct calls from each definition. Decorators show how routes and commands are wired. JavaScript sections index named declarations. See the [JavaScript guide](javascript.md) for anonymous callbacks.

## Python

### [app.py](../../app.py)

Application entry point. The browser scripts call the same Flask routes as HTML navigation. Public URLs retain their original paths.

#### [_load_secret()](../../app.py#L36)

Return the JWT signing key from the environment or an atomically created private file. The local file keeps sessions valid across restarts.

Calls in the body · `os.environ.get`, `Path(os.environ.get('SITE_DATA_DIR', Path(__file__).parent / 'instance')).resolve`, `Path`, `folder.mkdir`, `secret_file.exists`, `NamedTemporaryFile`, `pending.write`, `secrets.token_urlsafe`, `pending.flush`, `os.link`, `secret_file.stat`, `secret_file.chmod`

Return sites · [L40](../../app.py#L40), [L59](../../app.py#L59)

#### [create_app()](../../app.py#L62)

Configure Flask, the database, and HTTP protections.

Calls in the body · `Path(os.environ.get('SITE_DATA_DIR', Path(__file__).parent / 'instance')).resolve`, `Path`, `os.environ.get`, `Flask`, `str`, `_load_secret`, `timedelta`, `JWTManager`, `db.init_app`, `app.app_context`, `db.create_all`, `migrate_first_password`

Return sites · [L275](../../app.py#L275)

#### [create_app.token_revoked(_header, payload)](../../app.py#L97)

Reject tokens for revoked sessions, deleted accounts, and suspended accounts.

Decorators · `jwt.token_in_blocklist_loader`

Calls in the body · `db.session.get`, `payload.get`, `is_session_revoked`

Return sites · [L103](../../app.py#L103), [L104](../../app.py#L104)

#### [create_app.check_site_pause()](../../app.py#L107)

Allow only the owner to keep using the site while it is suspended.

Decorators · `app.before_request`

Calls in the body · `block_if_site_paused`

Return sites · [L111](../../app.py#L111)

#### [create_app.require_first_password()](../../app.py#L114)

Require the first password change before opening the rest of the site.

Decorators · `app.before_request`

Calls in the body · `enforce_first_password`

Return sites · [L118](../../app.py#L118)

#### [create_app.enforce_workspace_access()](../../app.py#L121)

Keep students out of moderator, administrator, and owner areas.

Decorators · `app.before_request`

Calls in the body · `check_workspace_access`

Return sites · [L125](../../app.py#L125)

#### [create_app.missing_token(reason)](../../app.py#L128)

Decorators · `jwt.unauthorized_loader`

Calls in the body · `wants_html`, `redirect_to_login`, `str(reason).lower`, `str`, `jsonify`

Return sites · [L130](../../app.py#L130), [L132](../../app.py#L132), [L133](../../app.py#L133)

#### [create_app.invalid_token(_reason)](../../app.py#L136)

Decorators · `jwt.invalid_token_loader`

Calls in the body · `wants_html`, `redirect_to_login`, `jsonify`

Return sites · [L138](../../app.py#L138), [L139](../../app.py#L139)

#### [create_app.expired_token(_header, _payload)](../../app.py#L142)

Decorators · `jwt.expired_token_loader`

Calls in the body · `wants_html`, `redirect_to_login`, `jsonify`

Return sites · [L144](../../app.py#L144), [L145](../../app.py#L145)

#### [create_app.revoked_token(_header, _payload)](../../app.py#L148)

Decorators · `jwt.revoked_token_loader`

Calls in the body · `wants_html`, `redirect_to_login`, `jsonify`

Return sites · [L150](../../app.py#L150), [L151](../../app.py#L151)

#### [create_app.active_appearance()](../../app.py#L154)

Decorators · `app.context_processor`

Calls in the body · `optional_user`, `account_theme`, `preferences`, `template_language`

Return sites · [L161](../../app.py#L161)

#### [create_app.security_headers(response)](../../app.py#L164)

Add response headers that limit sniffing, framing, and referrer disclosure.

Decorators · `app.after_request`

Calls in the body · `record_session_activity`, `request.path.startswith`

Return sites · [L176](../../app.py#L176)

#### [create_app.not_found(_error)](../../app.py#L179)

Decorators · `app.errorhandler(404)`

Calls in the body · `error_response`, `app.errorhandler`

Return sites · [L180](../../app.py#L180)

#### [create_app.too_large(_error)](../../app.py#L183)

Decorators · `app.errorhandler(413)`

Calls in the body · `error_response`, `app.errorhandler`

Return sites · [L184](../../app.py#L184)

#### [create_app.unexpected(error)](../../app.py#L187)

Decorators · `app.errorhandler(Exception)`

Calls in the body · `isinstance`, `wants_html`, `redirect_to_login`, `str(error).lower`, `str`, `jsonify`, `{400: 'Requête invalide.', 405: 'La méthode n’est pas autorisée pour cette page.'}.get`, `error_response`, `app.logger.exception`, `app.errorhandler`

Return sites · [L192](../../app.py#L192), [L194](../../app.py#L194), [L195](../../app.py#L195), [L201](../../app.py#L201), [L203](../../app.py#L203)

#### [create_app.root()](../../app.py#L206)

Redirect the root URL to the home page.

Decorators · `app.route('/')`

Calls in the body · `redirect`, `app.route`

Return sites · [L208](../../app.py#L208)

#### [create_app.accueil()](../../app.py#L211)

Show the main page for browsing, reading, and publishing sheets.

Decorators · `app.route('/accueil')`

Calls in the body · `render_template`, `app.route`

Return sites · [L213](../../app.py#L213)

#### [create_app.upload_file(matiere, classe, specialite)](../../app.py#L217)

Publish a sheet under the signed-in account.

Decorators · `app.route('/upload/<matiere>/<classe>/<specialite>', methods=['POST'])`, `jwt_required()`

Calls in the body · `db.session.get`, `get_jwt_identity`, `jsonify`, `store_upload`, `request.files.get`, `request.form.get`, `app.route`, `jwt_required`

Return sites · [L221](../../app.py#L221), [L223](../../app.py#L223), [L224](../../app.py#L224)

#### [create_app.download_file(matiere, classe, specialite, file_id)](../../app.py#L236)

Send the document as an attachment, available without signing in. Use a sanitized name and a neutral content type.

Decorators · `app.route('/download/<matiere>/<classe>/<specialite>/<file_id>', methods=['GET'])`, `jwt_required(optional=True)`

Calls in the body · `resolve_download`, `counted_download`, `get_jwt_identity`, `db.session.get`, `remember_download`, `db.session.commit`, `send_file`, `BytesIO`, `app.route`, `jwt_required`

Return sites · [L240](../../app.py#L240), [L259](../../app.py#L259)

#### [enforce_single_owner()](../../app.py#L278)

Keep the oldest owner and prevent a second one. Run the required column migrations before querying the SQLite user table.

Calls in the body · `migrate_first_password`, `User.query.filter_by(role='owner').order_by(User.created_at.asc(), User.id.asc()).all`, `User.query.filter_by(role='owner').order_by`, `User.query.filter_by`, `User.created_at.asc`, `User.id.asc`, `len`, `db.session.commit`, `db.engine.url.get_backend_name`, `db.session.execute`, `text`

Return sites · [L291](../../app.py#L291)

#### [migrate_comment_correction()](../../app.py#L299)

Add the corrected column to databases created before correction tracking.

Calls in the body · `db.engine.url.get_backend_name`, `db.session.execute(text('PRAGMA table_info(comments)')).all`, `db.session.execute`, `text`, `any`, `db.session.commit`

Return sites · [L302](../../app.py#L302), [L305](../../app.py#L305)

#### [migrate_first_password()](../../app.py#L312)

Add first-password tracking to older databases. Require a change for new accounts while leaving existing passwords usable.

Calls in the body · `db.engine.url.get_backend_name`, `db.session.execute(text('PRAGMA table_info(users)')).all`, `db.session.execute`, `text`, `any`, `db.session.commit`

Return sites · [L315](../../app.py#L315), [L318](../../app.py#L318)

#### [record_session_activity()](../../app.py#L325)

Record activity after a request has verified its session token.

Calls in the body · `get_jwt`, `claims.get`, `touch_session`, `app.logger.exception`

Return sites · [L334](../../app.py#L334), [L337](../../app.py#L337)

### [internal/__init__.py](../../internal/__init__.py)

### [internal/admin/__init__.py](../../internal/admin/__init__.py)

Administration blueprint at /admin.

### [internal/admin/routes.py](../../internal/admin/routes.py)

Administrator routes for account and sheet management.

#### [_admin_only()](../../internal/admin/routes.py#L23)

Require a signed-in administrator or owner.

Calls in the body · `require_user`, `require_roles`

Return sites · [L27](../../internal/admin/routes.py#L27), [L30](../../internal/admin/routes.py#L30), [L31](../../internal/admin/routes.py#L31)

#### [dashboard()](../../internal/admin/routes.py#L36)

Show the course browser and sheet moderation dashboard.

Decorators · `admin_bp.route('/dashboard', methods=['GET'])`, `jwt_required()`

Calls in the body · `_admin_only`, `render_template`, `public_profile`, `admin_bp.route`, `jwt_required`

Return sites · [L40](../../internal/admin/routes.py#L40), [L41](../../internal/admin/routes.py#L41)

#### [comptes_page()](../../internal/admin/routes.py#L52)

List accounts with role changes and suspensions.

Decorators · `admin_bp.route('/comptes-page', methods=['GET'])`, `jwt_required()`

Calls in the body · `_admin_only`, `render_template`, `public_profile`, `list_profiles`, `admin_bp.route`, `jwt_required`

Return sites · [L56](../../internal/admin/routes.py#L56), [L57](../../internal/admin/routes.py#L57)

#### [recherche_comptes()](../../internal/admin/routes.py#L69)

Filter accounts by name, role, or status for authorized staff.

Decorators · `admin_bp.route('/comptes/recherche', methods=['GET'])`, `jwt_required()`

Calls in the body · `_admin_only`, `search_accounts`, `jsonify`, `admin_bp.route`, `jwt_required`

Return sites · [L73](../../internal/admin/routes.py#L73), [L76](../../internal/admin/routes.py#L76), [L77](../../internal/admin/routes.py#L77)

#### [modify_file(file_id)](../../internal/admin/routes.py#L82)

Show the sheet editor regardless of who authored the sheet.

Decorators · `admin_bp.route('/dashboard/modify/<file_id>', methods=['GET'])`, `jwt_required()`

Calls in the body · `_admin_only`, `owner_of`, `read_metadata`, `error_response`, `render_template`, `public_metadata`, `admin_bp.route`, `jwt_required`

Return sites · [L86](../../internal/admin/routes.py#L86), [L89](../../internal/admin/routes.py#L89), [L92](../../internal/admin/routes.py#L92), [L93](../../internal/admin/routes.py#L93)

#### [save_modified_file(file_id)](../../internal/admin/routes.py#L104)

Save a moderation edit while preserving the original author.

Decorators · `admin_bp.route('/dashboard/modify/save/<file_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_admin_only`, `owner_of`, `update_file`, `request.files.get`, `admin_bp.route`, `jwt_required`

Return sites · [L108](../../internal/admin/routes.py#L108), [L111](../../internal/admin/routes.py#L111), [L112](../../internal/admin/routes.py#L112)

#### [delete_file(file_id)](../../internal/admin/routes.py#L117)

Delete a sheet and remove it from its author’s account.

Decorators · `admin_bp.route('/dashboard/delete/<file_id>', methods=['DELETE'])`, `jwt_required()`

Calls in the body · `_admin_only`, `remove_file`, `admin_bp.route`, `jwt_required`

Return sites · [L121](../../internal/admin/routes.py#L121), [L122](../../internal/admin/routes.py#L122)

#### [ban_user(user_id)](../../internal/admin/routes.py#L127)

Suspend a student or moderator and revoke active sessions.

Decorators · `admin_bp.route('/dashboard/ban/<user_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_admin_only`, `set_ban`, `admin_bp.route`, `jwt_required`

Return sites · [L131](../../internal/admin/routes.py#L131), [L132](../../internal/admin/routes.py#L132)

#### [unban_user(user_id)](../../internal/admin/routes.py#L137)

Reactivate a suspended account.

Decorators · `admin_bp.route('/dashboard/unban/<user_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_admin_only`, `set_ban`, `admin_bp.route`, `jwt_required`

Return sites · [L141](../../internal/admin/routes.py#L141), [L142](../../internal/admin/routes.py#L142)

#### [change_role(user_id)](../../internal/admin/routes.py#L147)

Set the role to student, moderator, or administrator when permitted.

Decorators · `admin_bp.route('/dashboard/role/<user_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_admin_only`, `request.get_json`, `isinstance`, `jsonify`, `set_role`, `data.get`, `admin_bp.route`, `jwt_required`

Return sites · [L151](../../internal/admin/routes.py#L151), [L154](../../internal/admin/routes.py#L154), [L155](../../internal/admin/routes.py#L155)

#### [compte_formulaire(user_id=None)](../../internal/admin/routes.py#L161)

Create an account or update its identity and temporary password.

Decorators · `admin_bp.route('/comptes/creer', methods=['GET', 'POST'])`, `admin_bp.route('/comptes/<user_id>/modifier', methods=['GET', 'POST'])`, `jwt_required()`

Calls in the body · `_admin_only`, `db.session.get`, `error_response`, `can_moderate`, `render_template`, `request.form.get('name', '').strip`, `request.form.get`, `request.form.get('surname', '').strip`, `request.form.get('username', '').strip`, `len`, `jsonify`, `password.casefold`

Return sites · [L165](../../internal/admin/routes.py#L165), [L171](../../internal/admin/routes.py#L171), [L173](../../internal/admin/routes.py#L173), [L176](../../internal/admin/routes.py#L176), [L183](../../internal/admin/routes.py#L183), [L185](../../internal/admin/routes.py#L185), [L191](../../internal/admin/routes.py#L191), [L211](../../internal/admin/routes.py#L211), [L214](../../internal/admin/routes.py#L214)

### [internal/auth/__init__.py](../../internal/auth/__init__.py)

Authentication blueprint at /auth.

### [internal/auth/routes.py](../../internal/auth/routes.py)

Login and logout. The HttpOnly cookie contains the signed token. JavaScript reads only the separate CSRF cookie for writes.

#### [_max_attempts()](../../internal/auth/routes.py#L42)

Return the maximum failures allowed per username in a ten-minute window.

Calls in the body · `max`, `int`, `os.environ.get`

Return sites · [L47](../../internal/auth/routes.py#L47), [L49](../../internal/auth/routes.py#L49)

#### [_attempt_key(username)](../../internal/auth/routes.py#L52)

Calls in the body · `(username or '').strip().lower`, `(username or '').strip`

Return sites · [L53](../../internal/auth/routes.py#L53)

#### [login_blocked(username)](../../internal/auth/routes.py#L56)

Check recent failures for a username. Limiting by username avoids blocking everyone behind a shared school IP address.

Calls in the body · `LoginFailure.query.filter(LoginFailure.username == _attempt_key(username), LoginFailure.occurred_at > time.time() - _WINDOW_SECONDS).count`, `LoginFailure.query.filter`, `_attempt_key`, `time.time`, `_max_attempts`

Return sites · [L58](../../internal/auth/routes.py#L58)

#### [login_failed(username)](../../internal/auth/routes.py#L64)

Record a failed login and purge expired attempts.

Calls in the body · `time.time`, `LoginFailure.query.filter(LoginFailure.occurred_at <= now - _WINDOW_SECONDS).delete`, `LoginFailure.query.filter`, `db.session.add`, `LoginFailure`, `_attempt_key`, `db.session.commit`

#### [login_succeeded(username)](../../internal/auth/routes.py#L72)

Clear this username’s failures after successful login.

Calls in the body · `LoginFailure.query.filter_by(username=_attempt_key(username)).delete`, `LoginFailure.query.filter_by`, `_attempt_key`, `db.session.commit`

#### [etat_tentatives()](../../internal/auth/routes.py#L78)

Summarize usernames currently tracked and blocked.

Calls in the body · `db.session.query(LoginFailure.username, db.func.count()).filter(LoginFailure.occurred_at > time.time() - _WINDOW_SECONDS).group_by(LoginFailure.username).order_by(LoginFailure.username).all`, `db.session.query(LoginFailure.username, db.func.count()).filter(LoginFailure.occurred_at > time.time() - _WINDOW_SECONDS).group_by(LoginFailure.username).order_by`, `db.session.query(LoginFailure.username, db.func.count()).filter(LoginFailure.occurred_at > time.time() - _WINDOW_SECONDS).group_by`, `db.session.query(LoginFailure.username, db.func.count()).filter`, `db.session.query`, `db.func.count`, `time.time`, `_max_attempts`, `len`

Return sites · [L88](../../internal/auth/routes.py#L88)

#### [login()](../../internal/auth/routes.py#L92)

Verify the credentials and set the session cookies.

Decorators · `auth_bp.route('/login', methods=['POST'])`

Calls in the body · `request.get_json`, `isinstance`, `jsonify`, `data.get`, `username.strip`, `len`, `login_blocked`, `User.query.filter_by(username=username).first`, `User.query.filter_by`, `check_password_hash`, `login_failed`, `lire_etat`

Return sites · [L97](../../internal/auth/routes.py#L97), [L102](../../internal/auth/routes.py#L102), [L107](../../internal/auth/routes.py#L107), [L110](../../internal/auth/routes.py#L110), [L116](../../internal/auth/routes.py#L116), [L119](../../internal/auth/routes.py#L119), [L122](../../internal/auth/routes.py#L122), [L142](../../internal/auth/routes.py#L142)

#### [me()](../../internal/auth/routes.py#L147)

Return the signed-in identity used by the navigation menu.

Decorators · `auth_bp.route('/me', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `public_profile`, `account_theme`, `account_language`, `setting`, `jsonify`, `auth_bp.route`, `jwt_required`

Return sites · [L151](../../internal/auth/routes.py#L151), [L156](../../internal/auth/routes.py#L156)

#### [login_page()](../../internal/auth/routes.py#L160)

Show the sign-in form and pass a sanitized return path to the script.

Decorators · `auth_bp.route('/login-page', methods=['GET'])`

Calls in the body · `safe_next_url`, `request.args.get`, `render_template`, `lire_etat`, `auth_bp.route`

Return sites · [L163](../../internal/auth/routes.py#L163)

#### [logout_page()](../../internal/auth/routes.py#L172)

Show the confirmation page before ending the session.

Decorators · `auth_bp.route('/logout-page', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `render_template`, `public_profile`, `home_for_role`, `auth_bp.route`, `jwt_required`

Return sites · [L176](../../internal/auth/routes.py#L176), [L177](../../internal/auth/routes.py#L177)

#### [_refus_mot_de_passe(user, actuel, nouveau, confirmation)](../../internal/auth/routes.py#L184)

Return None when the new password is allowed to replace the current one.

Calls in the body · `isinstance`, `len`, `login_blocked`, `check_password_hash`, `login_failed`, `nouveau.casefold`, `user.username.casefold`

Return sites · [L187](../../internal/auth/routes.py#L187), [L189](../../internal/auth/routes.py#L189), [L191](../../internal/auth/routes.py#L191), [L194](../../internal/auth/routes.py#L194), [L196](../../internal/auth/routes.py#L196), [L198](../../internal/auth/routes.py#L198), [L200](../../internal/auth/routes.py#L200), [L202](../../internal/auth/routes.py#L202), [L203](../../internal/auth/routes.py#L203)

#### [mot_de_passe_page()](../../internal/auth/routes.py#L208)

Show the required first-password form or the voluntary change form.

Decorators · `auth_bp.route('/mot-de-passe', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `render_template`, `bool`, `safe_role_destination`, `request.args.get`, `auth_bp.route`, `jwt_required`

Return sites · [L212](../../internal/auth/routes.py#L212), [L213](../../internal/auth/routes.py#L213)

#### [changer_mot_de_passe()](../../internal/auth/routes.py#L222)

Verify the current password and save the replacement.

Decorators · `auth_bp.route('/mot-de-passe', methods=['POST'])`, `jwt_required()`

Calls in the body · `require_user`, `request.get_json`, `isinstance`, `jsonify`, `_refus_mot_de_passe`, `data.get`, `generate_password_hash`, `revoke_sessions`, `get_jwt`, `db.session.commit`, `login_succeeded`, `setting`

Return sites · [L227](../../internal/auth/routes.py#L227), [L230](../../internal/auth/routes.py#L230), [L239](../../internal/auth/routes.py#L239), [L246](../../internal/auth/routes.py#L246)

#### [logout()](../../internal/auth/routes.py#L256)

Clear JWT and CSRF cookies and close the tracked session.

Decorators · `auth_bp.route('/logout', methods=['POST'])`, `jwt_required()`

Calls in the body · `get_jwt_identity`, `close_session`, `get_jwt().get`, `get_jwt`, `current_app.logger.exception`, `jsonify`, `unset_jwt_cookies`, `auth_bp.route`, `jwt_required`

Return sites · [L265](../../internal/auth/routes.py#L265)

#### [parametres()](../../internal/auth/routes.py#L270)

Show available themes and save the signed-in account’s preference.

Decorators · `auth_bp.route('/parametres', methods=['GET', 'POST'])`, `jwt_required()`

Calls in the body · `require_user`, `account_theme`, `safe_role_destination`, `request.values.get`, `render_template`, `preferences`, `request.form.get`, `jsonify`, `insert(Appearance).values`, `insert`, `db.session.execute`, `statement.on_conflict_do_update`

Return sites · [L274](../../internal/auth/routes.py#L274), [L278](../../internal/auth/routes.py#L278), [L285](../../internal/auth/routes.py#L285), [L292](../../internal/auth/routes.py#L292), [L293](../../internal/auth/routes.py#L293)

#### [changer_langue()](../../internal/auth/routes.py#L298)

Decorators · `auth_bp.post('/parametres/langue')`, `jwt_required()`

Calls in the body · `require_user`, `request.form.get`, `jsonify`, `translate`, `insert(LanguagePreference).values`, `insert`, `db.session.execute`, `statement.on_conflict_do_update`, `db.session.commit`, `url_for`, `response.set_cookie`, `auth_bp.post`

Return sites · [L301](../../internal/auth/routes.py#L301), [L304](../../internal/auth/routes.py#L304), [L315](../../internal/auth/routes.py#L315)

### [internal/community/__init__.py](../../internal/community/__init__.py)

### [internal/community/routes.py](../../internal/community/routes.py)

Community reports, moderation, and private messages.

#### [inbox()](../../internal/community/routes.py#L17)

Decorators · `community_bp.get('/messages')`, `jwt_required()`

Calls in the body · `require_user`, `Notification.query.filter_by(recipient_id=user.id).order_by(Notification.created_at.desc(), Notification.id.desc()).paginate`, `Notification.query.filter_by(recipient_id=user.id).order_by`, `Notification.query.filter_by`, `Notification.created_at.desc`, `Notification.id.desc`, `render_template`, `community_bp.get`, `jwt_required`

Return sites · [L20](../../internal/community/routes.py#L20), [L24](../../internal/community/routes.py#L24)

#### [report()](../../internal/community/routes.py#L29)

Decorators · `community_bp.route('/signaler', methods=['GET', 'POST'])`, `jwt_required()`

Calls in the body · `require_user`, `request.values.get`, `db.session.get`, `error_response`, `render_template`, `User.query.filter_by(username=request.form.get('username', '').strip()).first`, `User.query.filter_by`, `request.form.get('username', '').strip`, `request.form.get`, `jsonify`, `clean_text`, `db.session.add`

Return sites · [L32](../../internal/community/routes.py#L32), [L36](../../internal/community/routes.py#L36), [L38](../../internal/community/routes.py#L38), [L43](../../internal/community/routes.py#L43), [L46](../../internal/community/routes.py#L46), [L51](../../internal/community/routes.py#L51)

#### [moderation()](../../internal/community/routes.py#L56)

Decorators · `community_bp.route('/moderation', methods=['GET', 'POST'])`, `jwt_required()`

Calls in the body · `require_user`, `require_roles`, `ModerationReport.query.filter_by(resolved=False).join(User, User.id == ModerationReport.target_id).with_entities`, `ModerationReport.query.filter_by(resolved=False).join`, `ModerationReport.query.filter_by`, `reports.filter`, `User.role.in_`, `render_template`, `reports.order_by(ModerationReport.created_at.desc()).paginate`, `reports.order_by`, `ModerationReport.created_at.desc`, `request.form.get`

Return sites · [L59](../../internal/community/routes.py#L59), [L62](../../internal/community/routes.py#L62), [L71](../../internal/community/routes.py#L71), [L78](../../internal/community/routes.py#L78), [L82](../../internal/community/routes.py#L82), [L85](../../internal/community/routes.py#L85), [L88](../../internal/community/routes.py#L88), [L90](../../internal/community/routes.py#L90), [L96](../../internal/community/routes.py#L96), [L103](../../internal/community/routes.py#L103), [L105](../../internal/community/routes.py#L105)

### [internal/contact/__init__.py](../../internal/contact/__init__.py)

Private technical reports and optional images for the site owner.

### [internal/contact/routes.py](../../internal/contact/routes.py)

Private technical reports visible to the site owner.

#### [contact_page()](../../internal/contact/routes.py#L20)

Decorators · `contact_bp.get('/contact-page')`, `jwt_required()`

Calls in the body · `render_template`, `contact_bp.get`, `jwt_required`

Return sites · [L21](../../internal/contact/routes.py#L21)

#### [submit_contact()](../../internal/contact/routes.py#L26)

Decorators · `contact_bp.post('/submit-contact')`, `jwt_required()`

Calls in the body · `require_user`, `request.form.get`, `request.form.get('title', '').strip`, `request.form.get('message', '').strip`, `range`, `len`, `jsonify`, `IssueReport`, `request.files.get`, `image.stream.read`, `Image.open`, `io.BytesIO`

Return sites · [L29](../../internal/contact/routes.py#L29), [L35](../../internal/contact/routes.py#L35), [L42](../../internal/contact/routes.py#L42), [L46](../../internal/contact/routes.py#L46), [L49](../../internal/contact/routes.py#L49), [L55](../../internal/contact/routes.py#L55)

#### [_owner_only()](../../internal/contact/routes.py#L58)

Calls in the body · `require_user`, `error_response`

Return sites · [L61](../../internal/contact/routes.py#L61), [L63](../../internal/contact/routes.py#L63), [L64](../../internal/contact/routes.py#L64)

#### [reports_page()](../../internal/contact/routes.py#L69)

Decorators · `contact_bp.get('/signalements')`, `jwt_required()`

Calls in the body · `_owner_only`, `IssueReport.query.options(defer(IssueReport.image)).order_by(IssueReport.priority.desc(), IssueReport.created_at.desc()).paginate`, `IssueReport.query.options(defer(IssueReport.image)).order_by`, `IssueReport.query.options`, `defer`, `IssueReport.priority.desc`, `IssueReport.created_at.desc`, `render_template`, `contact_bp.get`, `jwt_required`

Return sites · [L72](../../internal/contact/routes.py#L72), [L76](../../internal/contact/routes.py#L76)

#### [report_image(report_id)](../../internal/contact/routes.py#L81)

Decorators · `contact_bp.get('/signalements/<report_id>/image')`, `jwt_required()`

Calls in the body · `_owner_only`, `db.session.get`, `error_response`, `Response`, `contact_bp.get`, `jwt_required`

Return sites · [L84](../../internal/contact/routes.py#L84), [L87](../../internal/contact/routes.py#L87), [L88](../../internal/contact/routes.py#L88)

### [internal/database/__init__.py](../../internal/database/__init__.py)

Shared SQLAlchemy instance and account models.

### [internal/database/migration.py](../../internal/database/migration.py)

Seed the course catalog and explicitly migrate a legacy installation.

#### [seed_courses()](../../internal/database/migration.py#L15)

Calls in the body · `Path(__file__).with_name`, `Path`, `dict`, `json.loads`, `catalog.read_text`, `db.session.execute`, `insert(Course).values(rows).on_conflict_do_nothing`, `insert(Course).values`, `insert`

#### [_inside(path, parent)](../../internal/database/migration.py#L24)

Calls in the body · `path.is_symlink`, `path.resolve`, `path.relative_to`

Return sites · [L25](../../internal/database/migration.py#L25)

#### [import_legacy(root)](../../internal/database/migration.py#L28)

Import legacy documents in one transaction while leaving original files intact.

Calls in the body · `root.resolve`, `courses.is_dir`, `uploads.is_dir`, `ValueError`, `set`, `sorted`, `courses.glob`, `path.is_dir`, `_inside`, `path.relative_to`, `all`, `segment_ok`

Return sites · [L100](../../internal/database/migration.py#L100)

#### [register_storage_commands(app)](../../internal/database/migration.py#L103)

#### [register_storage_commands.migrate_command(source)](../../internal/database/migration.py#L106)

Import legacy documents into a database already restored from backup.

Decorators · `app.cli.command('importer-ancien-site')`, `click.argument('source', type=click.Path(path_type=Path, exists=True, file_okay=False))`

Calls in the body · `import_legacy`, `db.session.rollback`, `click.ClickException`, `str`, `click.echo`, `app.cli.command`, `click.argument`, `click.Path`

#### [register_storage_commands.create_owner(identifiant, mot_de_passe)](../../internal/database/migration.py#L118)

Create the first owner using a temporary password chosen on the server.

Decorators · `app.cli.command('creer-proprietaire')`, `click.option('--identifiant', prompt=True)`, `click.password_option('--mot-de-passe', prompt='Mot de passe provisoire', confirmation_prompt=True)`

Calls in the body · `identifiant.strip`, `len`, `username.casefold`, `mot_de_passe.casefold`, `click.ClickException`, `User.query.filter((User.role == 'owner') | (User.username == username)).first`, `User.query.filter`, `db.session.add`, `User`, `generate_password_hash`, `db.session.merge`, `SiteSetting`

### [internal/database/model.py](../../internal/database/model.py)

SQLite models for accounts, sessions, sheets, course categories, reports, and settings.

#### [generate_uuid()](../../internal/database/model.py#L11)

Generate a unique account identifier separate from sheet identifiers.

Calls in the body · `str`, `uuid.uuid4`

Return sites · [L13](../../internal/database/model.py#L13)

#### [User(db.Model)](../../internal/database/model.py#L16)

An account with the student, moderator, administrator, or owner role.

Columns · `id`, `name`, `surname`, `username`, `password`, `role`, `is_ban`, `must_change_password`, `download_ids`, `download_metadatas`, `uploaded_files`, `uploaded_metadatas`, `created_at`, `updated_at`

#### [User.__repr__(self)](../../internal/database/model.py#L40)

Return sites · [L41](../../internal/database/model.py#L41)

#### [LoginFailure(db.Model)](../../internal/database/model.py#L44)

An authentication failure shared by all workers through SQLite.

Columns · `id`, `username`, `occurred_at`

#### [Presence(db.Model)](../../internal/database/model.py#L54)

A session tracked using the JWT ID, from sign-in until expiration or logout.

Columns · `jti`, `user_id`, `created_at`, `last_seen`, `expires_at`, `user_agent`, `revoked`

#### [Star(db.Model)](../../internal/database/model.py#L68)

One star per account and sheet.

Columns · `id`, `user_id`, `file_id`, `created_at`

#### [Comment(db.Model)](../../internal/database/model.py#L82)

Feedback on a sheet with a defined audience and a single handler. Existing audience and status keys are part of the stored data contract.

Columns · `id`, `file_id`, `author_id`, `audience`, `body`, `status`, `handler_id`, `corrected`, `created_at`, `updated_at`

#### [IssueReport(db.Model)](../../internal/database/model.py#L110)

A private technical report with an optional image.

Columns · `id`, `author_id`, `title`, `message`, `priority`, `image`, `image_type`, `created_at`

#### [Course(db.Model)](../../internal/database/model.py#L123)

A course category that can exist without any sheets.

Columns · `subject`, `school_class`, `speciality`

#### [Sheet(db.Model)](../../internal/database/model.py#L131)

A sheet and its document stored in the same SQLite transaction.

Columns · `id`, `owner_id`, `subject`, `school_class`, `speciality`, `metadata_json`, `size`, `updated_at`

#### [SiteSetting(db.Model)](../../internal/database/model.py#L148)

Columns · `key`, `value`

#### [Appearance(db.Model)](../../internal/database/model.py#L153)

The account’s theme preference shared across its devices.

Columns · `user_id`, `theme`

#### [LanguagePreference(db.Model)](../../internal/database/model.py#L160)

The language selected in the account’s interface settings.

Columns · `user_id`, `language`

#### [ModerationReport(db.Model)](../../internal/database/model.py#L167)

Columns · `id`, `reporter_id`, `target_id`, `sheet_id`, `reason`, `resolved`, `created_at`

#### [Notification(db.Model)](../../internal/database/model.py#L177)

Columns · `id`, `recipient_id`, `sender_id`, `kind`, `body`, `created_at`

#### [SheetDownload(db.Model)](../../internal/database/model.py#L186)

Columns · `sheet_id`, `total`

### [internal/database/restore_legacy.py](../../internal/database/restore_legacy.py)

Copy a legacy database into an empty volume with the SQLite backup API.

#### [restore(source, target)](../../internal/database/restore_legacy.py#L9)

Calls in the body · `source.is_file`, `ValueError`, `target.open`, `closing`, `sqlite3.connect`, `source.resolve().as_uri`, `source.resolve`, `old_db.backup`, `list`, `new_db.execute`, `target.unlink`

### [internal/fiches/__init__.py](../../internal/fiches/__init__.py)

Sheet interactions including stars and comments.

### [internal/fiches/routes.py](../../internal/fiches/routes.py)

Routes for sheet stars and comments. Session authentication and CSRF protect writes.

#### [_connecte()](../../internal/fiches/routes.py#L15)

Calls in the body · `require_user`

Return sites · [L16](../../internal/fiches/routes.py#L16)

#### [_id_invalide(file_id)](../../internal/fiches/routes.py#L19)

Calls in the body · `is_uuid`, `jsonify`

Return sites · [L21](../../internal/fiches/routes.py#L21), [L22](../../internal/fiches/routes.py#L22)

#### [_reponse(resultat, erreur, code=200)](../../internal/fiches/routes.py#L25)

Calls in the body · `jsonify`

Return sites · [L27](../../internal/fiches/routes.py#L27), [L28](../../internal/fiches/routes.py#L28)

#### [etoile(file_id)](../../internal/fiches/routes.py#L33)

Add a star for this account or remove its existing star.

Decorators · `fiches_bp.route('/<file_id>/etoile', methods=['POST'])`, `jwt_required()`

Calls in the body · `_connecte`, `_id_invalide`, `_reponse`, `basculer`, `fiches_bp.route`, `jwt_required`

Return sites · [L37](../../internal/fiches/routes.py#L37), [L40](../../internal/fiches/routes.py#L40), [L41](../../internal/fiches/routes.py#L41)

#### [commentaires(file_id)](../../internal/fiches/routes.py#L46)

List comments on this sheet that the account is permitted to read.

Decorators · `fiches_bp.route('/<file_id>/commentaires', methods=['GET'])`, `jwt_required()`

Calls in the body · `_connecte`, `_id_invalide`, `_reponse`, `lister`, `fiches_bp.route`, `jwt_required`

Return sites · [L50](../../internal/fiches/routes.py#L50), [L53](../../internal/fiches/routes.py#L53), [L54](../../internal/fiches/routes.py#L54)

#### [ajouter_commentaire(file_id)](../../internal/fiches/routes.py#L59)

Create a comment from its text and audience.

Decorators · `fiches_bp.route('/<file_id>/commentaires', methods=['POST'])`, `jwt_required()`

Calls in the body · `_connecte`, `_id_invalide`, `jsonify`, `request.get_json`, `isinstance`, `publier`, `data.get`, `_reponse`, `fiches_bp.route`, `jwt_required`

Return sites · [L63](../../internal/fiches/routes.py#L63), [L66](../../internal/fiches/routes.py#L66), [L68](../../internal/fiches/routes.py#L68), [L71](../../internal/fiches/routes.py#L71), [L73](../../internal/fiches/routes.py#L73)

#### [prendre_commentaire(file_id, comment_id)](../../internal/fiches/routes.py#L78)

Assign the comment to the first authorized caller that claims it.

Decorators · `fiches_bp.route('/<file_id>/commentaires/<comment_id>/prendre', methods=['POST'])`, `jwt_required()`

Calls in the body · `_connecte`, `_id_invalide`, `_reponse`, `prendre`, `fiches_bp.route`, `jwt_required`

Return sites · [L82](../../internal/fiches/routes.py#L82), [L85](../../internal/fiches/routes.py#L85), [L86](../../internal/fiches/routes.py#L86)

#### [valider_commentaire(file_id, comment_id)](../../internal/fiches/routes.py#L91)

Mark a comment resolved if the caller is allowed to validate it.

Decorators · `fiches_bp.route('/<file_id>/commentaires/<comment_id>/valider', methods=['POST'])`, `jwt_required()`

Calls in the body · `_connecte`, `_id_invalide`, `_reponse`, `valider`, `fiches_bp.route`, `jwt_required`

Return sites · [L95](../../internal/fiches/routes.py#L95), [L98](../../internal/fiches/routes.py#L98), [L99](../../internal/fiches/routes.py#L99)

#### [retirer_commentaire(file_id, comment_id)](../../internal/fiches/routes.py#L104)

Remove a claimed comment after its handler updates the sheet.

Decorators · `fiches_bp.route('/<file_id>/commentaires/<comment_id>', methods=['DELETE'])`, `jwt_required()`

Calls in the body · `_connecte`, `_id_invalide`, `_reponse`, `retirer`, `fiches_bp.route`, `jwt_required`

Return sites · [L108](../../internal/fiches/routes.py#L108), [L111](../../internal/fiches/routes.py#L111), [L112](../../internal/fiches/routes.py#L112)

### [internal/info/__init__.py](../../internal/info/__init__.py)

Public course browsing blueprint at /info.

### [internal/info/routes.py](../../internal/info/routes.py)

Public catalog of courses and sheets.

#### [get_matiere()](../../internal/info/routes.py#L17)

Decorators · `info_bp.get('/matiere')`

Calls in the body · `sorted`, `categories`, `info_bp.get`

Return sites · [L18](../../internal/info/routes.py#L18)

#### [get_classe(matiere)](../../internal/info/routes.py#L22)

Decorators · `info_bp.get('/classe/<matiere>')`

Calls in the body · `categories`, `sorted`, `CLASS_ORDER.get`, `info_bp.get`

Return sites · [L25](../../internal/info/routes.py#L25), [L26](../../internal/info/routes.py#L26)

#### [get_specialite(matiere, classe)](../../internal/info/routes.py#L30)

Decorators · `info_bp.get('/specialite/<matiere>/<classe>')`

Calls in the body · `categories`, `sorted`, `info_bp.get`

Return sites · [L33](../../internal/info/routes.py#L33), [L34](../../internal/info/routes.py#L34)

#### [recherche()](../../internal/info/routes.py#L38)

Decorators · `info_bp.get('/recherche')`

Calls in the body · `search_sheets`, `optional_user`, `info_bp.get`

Return sites · [L41](../../internal/info/routes.py#L41), [L42](../../internal/info/routes.py#L42)

#### [get_top_sheets()](../../internal/info/routes.py#L46)

Return the default home ranking with the current account's star state.

Decorators · `info_bp.get('/top-sheets')`

Calls in the body · `top_sheets`, `annotate_stars`, `optional_user`, `info_bp.get`

Return sites · [L50](../../internal/info/routes.py#L50)

#### [get_files(matiere, classe, specialite)](../../internal/info/routes.py#L54)

Decorators · `info_bp.get('/files/<matiere>/<classe>/<specialite>')`

Calls in the body · `valid_category`, `Sheet.query.filter_by(subject=matiere, school_class=classe, speciality=specialite).order_by`, `Sheet.query.filter_by`, `dict`, `annotate_stars`, `optional_user`, `info_bp.get`

Return sites · [L56](../../internal/info/routes.py#L56), [L60](../../internal/info/routes.py#L60)

### [internal/legal/__init__.py](../../internal/legal/__init__.py)

Public legal information pages.

### [internal/legal/routes.py](../../internal/legal/routes.py)

Public legal, privacy, cookie, and license pages. These views do not query the database.

#### [mentions()](../../internal/legal/routes.py#L10)

Describe who publishes the site and what it does.

Decorators · `legal_bp.route('/mentions', methods=['GET'])`

Calls in the body · `render_template`, `legal_bp.route`

Return sites · [L12](../../internal/legal/routes.py#L12)

#### [confidentialite()](../../internal/legal/routes.py#L16)

Describe what data is kept, why, and for how long.

Decorators · `legal_bp.route('/confidentialite', methods=['GET'])`

Calls in the body · `render_template`, `legal_bp.route`

Return sites · [L18](../../internal/legal/routes.py#L18)

#### [cookies()](../../internal/legal/routes.py#L22)

List cookies and explain how to reset the acknowledgement.

Decorators · `legal_bp.route('/cookies', methods=['GET'])`

Calls in the body · `render_template`, `legal_bp.route`

Return sites · [L24](../../internal/legal/routes.py#L24)

#### [licences()](../../internal/legal/routes.py#L28)

Show the licenses of libraries used by the server.

Decorators · `legal_bp.route('/licences', methods=['GET'])`

Calls in the body · `render_template`, `legal_bp.route`

Return sites · [L30](../../internal/legal/routes.py#L30)

### [internal/moderator/__init__.py](../../internal/moderator/__init__.py)

Moderation blueprint at /moderator.

### [internal/moderator/routes.py](../../internal/moderator/routes.py)

Moderation routes for sheet edits and removals, and student suspensions.

#### [_staff_only()](../../internal/moderator/routes.py#L17)

Require a moderator, administrator, or owner account.

Calls in the body · `require_user`, `require_roles`

Return sites · [L21](../../internal/moderator/routes.py#L21), [L24](../../internal/moderator/routes.py#L24), [L25](../../internal/moderator/routes.py#L25)

#### [dashboard()](../../internal/moderator/routes.py#L30)

Show the course browser and sheet moderation dashboard.

Decorators · `moderator_bp.route('/dashboard', methods=['GET'])`, `jwt_required()`

Calls in the body · `_staff_only`, `render_template`, `public_profile`, `moderator_bp.route`, `jwt_required`

Return sites · [L34](../../internal/moderator/routes.py#L34), [L35](../../internal/moderator/routes.py#L35)

#### [comptes_page()](../../internal/moderator/routes.py#L46)

List accounts and provide a suspension action for students.

Decorators · `moderator_bp.route('/comptes-page', methods=['GET'])`, `jwt_required()`

Calls in the body · `_staff_only`, `render_template`, `public_profile`, `list_profiles`, `moderator_bp.route`, `jwt_required`

Return sites · [L50](../../internal/moderator/routes.py#L50), [L51](../../internal/moderator/routes.py#L51)

#### [recherche_comptes()](../../internal/moderator/routes.py#L63)

Filter accounts by name, role, or status. Student accounts cannot access this endpoint.

Decorators · `moderator_bp.route('/comptes/recherche', methods=['GET'])`, `jwt_required()`

Calls in the body · `_staff_only`, `search_accounts`, `jsonify`, `moderator_bp.route`, `jwt_required`

Return sites · [L67](../../internal/moderator/routes.py#L67), [L70](../../internal/moderator/routes.py#L70), [L71](../../internal/moderator/routes.py#L71)

#### [modify_file(file_id)](../../internal/moderator/routes.py#L76)

Show the sheet editing form.

Decorators · `moderator_bp.route('/dashboard/modify/<file_id>', methods=['GET'])`, `jwt_required()`

Calls in the body · `_staff_only`, `owner_of`, `read_metadata`, `error_response`, `render_template`, `public_metadata`, `moderator_bp.route`, `jwt_required`

Return sites · [L80](../../internal/moderator/routes.py#L80), [L83](../../internal/moderator/routes.py#L83), [L86](../../internal/moderator/routes.py#L86), [L87](../../internal/moderator/routes.py#L87)

#### [save_modified_file(file_id)](../../internal/moderator/routes.py#L98)

Save a moderation edit without changing authorship.

Decorators · `moderator_bp.route('/dashboard/modify/save/<file_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_staff_only`, `owner_of`, `update_file`, `request.files.get`, `moderator_bp.route`, `jwt_required`

Return sites · [L102](../../internal/moderator/routes.py#L102), [L105](../../internal/moderator/routes.py#L105), [L106](../../internal/moderator/routes.py#L106)

#### [delete_file(file_id)](../../internal/moderator/routes.py#L111)

Delete the sheet.

Decorators · `moderator_bp.route('/dashboard/delete/<file_id>', methods=['DELETE'])`, `jwt_required()`

Calls in the body · `_staff_only`, `remove_file`, `moderator_bp.route`, `jwt_required`

Return sites · [L115](../../internal/moderator/routes.py#L115), [L116](../../internal/moderator/routes.py#L116)

#### [ban_user(user_id)](../../internal/moderator/routes.py#L121)

Suspend a student while protecting staff accounts.

Decorators · `moderator_bp.route('/dashboard/ban/<user_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_staff_only`, `set_ban`, `moderator_bp.route`, `jwt_required`

Return sites · [L125](../../internal/moderator/routes.py#L125), [L126](../../internal/moderator/routes.py#L126)

#### [unban_user(user_id)](../../internal/moderator/routes.py#L131)

Reactivate a student account.

Decorators · `moderator_bp.route('/dashboard/unban/<user_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `_staff_only`, `set_ban`, `moderator_bp.route`, `jwt_required`

Return sites · [L135](../../internal/moderator/routes.py#L135), [L136](../../internal/moderator/routes.py#L136)

### [internal/owner/__init__.py](../../internal/owner/__init__.py)

Owner blueprint at /owner.

### [internal/owner/configuration.py](../../internal/owner/configuration.py)

Site preferences and the initial owner setup wizard.

#### [configure()](../../internal/owner/configuration.py#L19)

Decorators · `config_bp.route('/configuration', methods=['GET', 'POST'])`, `jwt_required()`

Calls in the body · `_owner_only`, `setting`, `render_template`, `preferences`, `request.form.get`, `jsonify`, `request.form.getlist`, `len`, `zip`, `username.strip`, `password.casefold`, `username.casefold`

Return sites · [L22](../../internal/owner/configuration.py#L22), [L25](../../internal/owner/configuration.py#L25), [L34](../../internal/owner/configuration.py#L34), [L40](../../internal/owner/configuration.py#L40), [L48](../../internal/owner/configuration.py#L48), [L64](../../internal/owner/configuration.py#L64), [L65](../../internal/owner/configuration.py#L65)

#### [storage()](../../internal/owner/configuration.py#L70)

Decorators · `config_bp.get('/stockage')`, `jwt_required()`

Calls in the body · `_owner_only`, `usage_percent`, `preferences`, `render_template`, `cleanup_candidates`, `config_bp.get`, `jwt_required`

Return sites · [L73](../../internal/owner/configuration.py#L73), [L76](../../internal/owner/configuration.py#L76)

### [internal/owner/routes.py](../../internal/owner/routes.py)

Owner-only audit, session information, and site-wide suspension controls.

#### [_owner_only()](../../internal/owner/routes.py#L16)

Calls in the body · `require_user`, `require_roles`

Return sites · [L19](../../internal/owner/routes.py#L19), [L22](../../internal/owner/routes.py#L22), [L23](../../internal/owner/routes.py#L23)

#### [audit_page()](../../internal/owner/routes.py#L28)

Render the audit, with initial metrics embedded in the response.

Decorators · `owner_bp.route('/audit', methods=['GET'])`, `jwt_required()`

Calls in the body · `_owner_only`, `render_template`, `public_profile`, `collecter_audit`, `owner_bp.route`, `jwt_required`

Return sites · [L32](../../internal/owner/routes.py#L32), [L33](../../internal/owner/routes.py#L33)

#### [audit_json()](../../internal/owner/routes.py#L43)

Return the current report for refreshing the page without navigation.

Decorators · `owner_bp.route('/audit.json', methods=['GET'])`, `jwt_required()`

Calls in the body · `_owner_only`, `jsonify`, `collecter_audit`, `owner_bp.route`, `jwt_required`

Return sites · [L47](../../internal/owner/routes.py#L47), [L48](../../internal/owner/routes.py#L48)

#### [basculer_site()](../../internal/owner/routes.py#L53)

Pause or resume the site using the boolean value in the suspendu field.

Decorators · `owner_bp.route('/site', methods=['POST'])`, `jwt_required()`

Calls in the body · `_owner_only`, `request.get_json`, `isinstance`, `data.get`, `jsonify`, `definir_suspension`, `collecter_audit`, `owner_bp.route`, `jwt_required`

Return sites · [L57](../../internal/owner/routes.py#L57), [L60](../../internal/owner/routes.py#L60), [L62](../../internal/owner/routes.py#L62)

#### [lancer_mise_a_jour()](../../internal/owner/routes.py#L67)

Decorators · `owner_bp.post('/mise-a-jour')`, `jwt_required()`

Calls in the body · `_owner_only`, `demander_mise_a_jour`, `jsonify`, `owner_bp.post`, `jwt_required`

Return sites · [L70](../../internal/owner/routes.py#L70), [L72](../../internal/owner/routes.py#L72)

### [internal/users/__init__.py](../../internal/users/__init__.py)

Student workspace blueprint at /users.

### [internal/users/routes.py](../../internal/users/routes.py)

Student workspace for browsing uploads and downloads and editing or deleting owned sheets.

#### [dashboard()](../../internal/users/routes.py#L22)

Show sent and downloaded sheets in the personal dashboard.

Decorators · `users_bp.route('/dashboard', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `annotate_stars`, `files_from_cache`, `fiche.get`, `render_template`, `public_profile`, `users_bp.route`, `jwt_required`

Return sites · [L26](../../internal/users/routes.py#L26), [L31](../../internal/users/routes.py#L31)

#### [audit_page()](../../internal/users/routes.py#L41)

Report only the sheets associated with the current account.

Decorators · `users_bp.route('/audit', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `render_template`, `public_profile`, `collecter_audit_perso`, `users_bp.route`, `jwt_required`

Return sites · [L45](../../internal/users/routes.py#L45), [L46](../../internal/users/routes.py#L46)

#### [audit_json()](../../internal/users/routes.py#L56)

Return fresh personal metrics for the same account without reloading the page.

Decorators · `users_bp.route('/audit.json', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `jsonify`, `collecter_audit_perso`, `users_bp.route`, `jwt_required`

Return sites · [L60](../../internal/users/routes.py#L60), [L61](../../internal/users/routes.py#L61)

#### [modify_file(file_id)](../../internal/users/routes.py#L66)

Show the editor for a sheet owned by the student.

Decorators · `users_bp.route('/dashboard/modify/<file_id>', methods=['GET'])`, `jwt_required()`

Calls in the body · `require_user`, `is_uuid`, `error_response`, `owner_of`, `read_metadata`, `render_template`, `public_metadata`, `users_bp.route`, `jwt_required`

Return sites · [L70](../../internal/users/routes.py#L70), [L72](../../internal/users/routes.py#L72), [L76](../../internal/users/routes.py#L76), [L78](../../internal/users/routes.py#L78), [L82](../../internal/users/routes.py#L82), [L84](../../internal/users/routes.py#L84)

#### [save_modified_file(file_id)](../../internal/users/routes.py#L95)

Save an edit from the sheet form.

Decorators · `users_bp.route('/dashboard/modify/save/<file_id>', methods=['POST'])`, `jwt_required()`

Calls in the body · `require_user`, `update_file`, `request.files.get`, `users_bp.route`, `jwt_required`

Return sites · [L99](../../internal/users/routes.py#L99), [L100](../../internal/users/routes.py#L100)

#### [delete_file(file_id)](../../internal/users/routes.py#L105)

Delete a sheet owned by the student.

Decorators · `users_bp.route('/dashboard/delete/<file_id>', methods=['DELETE'])`, `jwt_required()`

Calls in the body · `require_user`, `remove_file`, `users_bp.route`, `jwt_required`

Return sites · [L109](../../internal/users/routes.py#L109), [L110](../../internal/users/routes.py#L110)

### [internal/utils/__init__.py](../../internal/utils/__init__.py)

Shared file, path, access, and HTTP helpers.

### [internal/utils/access.py](../../internal/utils/access.py)

Account access and action checks. Roles are read from the database, so changes apply immediately.

#### [enforce_first_password()](../../internal/utils/access.py#L25)

Keep the site restricted until this account chooses a first password.

Calls in the body · `verify_jwt_in_request`, `load_current_user`, `request.path.startswith`, `wants_html`, `redirect`, `jsonify`

Return sites · [L30](../../internal/utils/access.py#L30), [L33](../../internal/utils/access.py#L33), [L35](../../internal/utils/access.py#L35), [L37](../../internal/utils/access.py#L37), [L38](../../internal/utils/access.py#L38)

#### [home_for_role(role)](../../internal/utils/access.py#L41)

Return the workspace URL for the role.

Return sites · [L44](../../internal/utils/access.py#L44), [L46](../../internal/utils/access.py#L46), [L48](../../internal/utils/access.py#L48), [L49](../../internal/utils/access.py#L49)

#### [is_path_allowed(role, chemin)](../../internal/utils/access.py#L52)

Check access to a path. Public pages remain available and role-specific areas are separated.

Calls in the body · `safe_next_url`, `chemin.startswith`

Return sites · [L55](../../internal/utils/access.py#L55), [L57](../../internal/utils/access.py#L57), [L59](../../internal/utils/access.py#L59), [L61](../../internal/utils/access.py#L61), [L63](../../internal/utils/access.py#L63), [L64](../../internal/utils/access.py#L64)

#### [safe_role_destination(role, chemin)](../../internal/utils/access.py#L67)

Return an allowed post-login destination or the role’s workspace.

Calls in the body · `home_for_role`, `is_path_allowed`

Return sites · [L70](../../internal/utils/access.py#L70), [L72](../../internal/utils/access.py#L72), [L73](../../internal/utils/access.py#L73)

#### [can_manage_sheet(acteur, proprietaire)](../../internal/utils/access.py#L76)

Check whether an active account may edit or remove a sheet. Students can act only on their own sheets.

Return sites · [L79](../../internal/utils/access.py#L79), [L81](../../internal/utils/access.py#L81), [L82](../../internal/utils/access.py#L82)

#### [check_workspace_access()](../../internal/utils/access.py#L85)

Reject access to a different role’s workspace before the view is called.

Calls in the body · `request.path.startswith`, `optional_user`, `is_path_allowed`, `wants_html`, `redirect`, `home_for_role`, `jsonify`

Return sites · [L88](../../internal/utils/access.py#L88), [L91](../../internal/utils/access.py#L91), [L93](../../internal/utils/access.py#L93), [L95](../../internal/utils/access.py#L95), [L96](../../internal/utils/access.py#L96)

#### [load_current_user()](../../internal/utils/access.py#L99)

Return the account associated with the token, if it still exists.

Calls in the body · `get_jwt_identity`, `db.session.get`

Return sites · [L103](../../internal/utils/access.py#L103), [L104](../../internal/utils/access.py#L104)

#### [optional_user()](../../internal/utils/access.py#L107)

Return the account for a valid current token. Public pages still work for anonymous requests.

Calls in the body · `verify_jwt_in_request`, `get_jwt_identity`, `is_uuid`, `db.session.get`

Return sites · [L112](../../internal/utils/access.py#L112), [L115](../../internal/utils/access.py#L115), [L118](../../internal/utils/access.py#L118), [L119](../../internal/utils/access.py#L119)

#### [require_user()](../../internal/utils/access.py#L122)

Return either the current account or an error response.

Calls in the body · `load_current_user`, `error_response`

Return sites · [L126](../../internal/utils/access.py#L126), [L128](../../internal/utils/access.py#L128), [L129](../../internal/utils/access.py#L129)

#### [require_roles(user, roles)](../../internal/utils/access.py#L132)

Require a listed role and redirect HTML requests to the account’s workspace when appropriate.

Calls in the body · `wants_html`, `redirect`, `home_for_role`, `jsonify`

Return sites · [L135](../../internal/utils/access.py#L135), [L137](../../internal/utils/access.py#L137), [L138](../../internal/utils/access.py#L138)

#### [can_moderate(actor, target)](../../internal/utils/access.py#L141)

Apply the suspension hierarchy. Accounts cannot suspend themselves or the owner.

Return sites · [L144](../../internal/utils/access.py#L144), [L146](../../internal/utils/access.py#L146), [L148](../../internal/utils/access.py#L148), [L150](../../internal/utils/access.py#L150), [L151](../../internal/utils/access.py#L151)

#### [set_ban(actor, target_id, banned)](../../internal/utils/access.py#L154)

Suspend or reactivate the target account if permitted.

Calls in the body · `is_uuid`, `jsonify`, `db.session.get`, `can_moderate`, `bool`, `revoke_sessions`, `db.session.commit`

Return sites · [L157](../../internal/utils/access.py#L157), [L159](../../internal/utils/access.py#L159), [L163](../../internal/utils/access.py#L163), [L165](../../internal/utils/access.py#L165), [L172](../../internal/utils/access.py#L172)

#### [set_role(actor, target_id, new_role)](../../internal/utils/access.py#L175)

Change another account’s role. Owner creation is handled by the dedicated CLI command.

Calls in the body · `jsonify`, `is_uuid`, `db.session.get`, `User.query.filter(User.role == 'admin', User.id != target.id).count`, `User.query.filter`, `db.session.commit`

Return sites · [L178](../../internal/utils/access.py#L178), [L180](../../internal/utils/access.py#L180), [L182](../../internal/utils/access.py#L182), [L186](../../internal/utils/access.py#L186), [L188](../../internal/utils/access.py#L188), [L190](../../internal/utils/access.py#L190), [L193](../../internal/utils/access.py#L193), [L199](../../internal/utils/access.py#L199), [L203](../../internal/utils/access.py#L203)

### [internal/utils/appearance.py](../../internal/utils/appearance.py)

Theme palettes and account appearance preferences.

#### [account_theme(user)](../../internal/utils/appearance.py#L12)

Calls in the body · `db.session.get`

Return sites · [L14](../../internal/utils/appearance.py#L14)

### [internal/utils/audit.py](../../internal/utils/audit.py)

Site-wide metrics for the owner’s audit, derived from SQLite.

#### [_taille_dossier(racine)](../../internal/utils/audit.py#L20)

Calls in the body · `Path`, `racine.is_dir`, `racine.rglob`, `chemin.is_symlink`, `chemin.is_file`, `chemin.stat`

Return sites · [L25](../../internal/utils/audit.py#L25), [L34](../../internal/utils/audit.py#L34)

#### [_taille_base()](../../internal/utils/audit.py#L37)

Calls in the body · `current_app.config.get`, `make_url`, `Path`, `chemin.is_file`, `chemin.stat`

Return sites · [L42](../../internal/utils/audit.py#L42), [L44](../../internal/utils/audit.py#L44), [L49](../../internal/utils/audit.py#L49), [L51](../../internal/utils/audit.py#L51), [L53](../../internal/utils/audit.py#L53)

#### [_naive(moment)](../../internal/utils/audit.py#L56)

Calls in the body · `moment.astimezone(timezone.utc).replace`, `moment.astimezone`

Return sites · [L58](../../internal/utils/audit.py#L58), [L60](../../internal/utils/audit.py#L60), [L61](../../internal/utils/audit.py#L61)

#### [_compte(user)](../../internal/utils/audit.py#L64)

Calls in the body · `_naive`, `_iso`

Return sites · [L67](../../internal/utils/audit.py#L67), [L68](../../internal/utils/audit.py#L68)

#### [_parcourir()](../../internal/utils/audit.py#L71)

Return sheets and empty categories without loading document blobs.

Calls in the body · `set`, `remplies.add`, `fiches.append`, `meta.get`, `bool`, `Path(meta.get('original_filename') or '').suffix.lower`, `Path`, `_iso`, `len`, `dict`, `sorted`

Return sites · [L86](../../internal/utils/audit.py#L86)

#### [collecter_audit()](../../internal/utils/audit.py#L95)

Build the JSON-compatible report from available data.

Calls in the body · `_maintenant`, `User.query.all`, `_parcourir`, `set`, `par_role.get`, `suspendus.append`, `len`, `fiches_lues.add`, `top_auteurs.append`, `top_lecteurs.append`, `top_auteurs.sort`, `top_lecteurs.sort`

Return sites · [L208](../../internal/utils/audit.py#L208)

#### [collecter_audit._crees_depuis(delta)](../../internal/utils/audit.py#L155)

Calls in the body · `sum`

Return sites · [L157](../../internal/utils/audit.py#L157)

#### [_fiche_courte(fiche)](../../internal/utils/audit.py#L304)

Return sites · [L305](../../internal/utils/audit.py#L305)

#### [_demarrage()](../../internal/utils/audit.py#L319)

Calls in the body · `_maintenant`

Return sites · [L323](../../internal/utils/audit.py#L323)

### [internal/utils/audit_perso.py](../../internal/utils/audit_perso.py)

Personal audit restricted to owned sheets and comments the account can read.

#### [_commentaires_visibles(user, file_ids)](../../internal/utils/audit_perso.py#L11)

Calls in the body · `Comment.query.filter(Comment.file_id.in_(file_ids)).order_by(Comment.created_at.desc()).all`, `Comment.query.filter(Comment.file_id.in_(file_ids)).order_by`, `Comment.query.filter`, `Comment.file_id.in_`, `Comment.created_at.desc`, `find_sheet`, `isinstance`, `meta.get`, `peut_voir`, `visibles.append`

Return sites · [L13](../../internal/utils/audit_perso.py#L13), [L27](../../internal/utils/audit_perso.py#L27)

#### [collecter_audit_perso(user)](../../internal/utils/audit_perso.py#L30)

Build a JSON-compatible personal audit report.

Calls in the body · `is_uuid`, `find_sheet`, `meta.get`, `public_sheet_view`, `sheet_size_bytes`, `fiches.append`, `annotate_stars`, `User.query.all`, `_commentaires_visibles`, `list`, `{'ouvert': 'ouverts', 'pris': 'pris', 'valide': 'valides'}.get`, `par_fiche.get`

Return sites · [L87](../../internal/utils/audit_perso.py#L87)

### [internal/utils/catalogue.py](../../internal/utils/catalogue.py)

SQLite-backed course and sheet catalog.

#### [categories(subject=None, school_class=None)](../../internal/utils/catalogue.py#L7)

Calls in the body · `query.filter_by`

Return sites · [L13](../../internal/utils/catalogue.py#L13)

#### [all_sheet_metadata()](../../internal/utils/catalogue.py#L16)

Return sites · [L17](../../internal/utils/catalogue.py#L17)

#### [top_sheets(limit=12)](../../internal/utils/catalogue.py#L20)

Return public sheet metadata ranked by stars without loading documents.

Calls in the body · `db.select(Star.file_id, db.func.count().label('stars')).group_by(Star.file_id).subquery`, `db.select(Star.file_id, db.func.count().label('stars')).group_by`, `db.select`, `db.func.count().label`, `db.func.count`, `db.select(Sheet.metadata_json).outerjoin(counts, counts.c.file_id == Sheet.id).order_by(db.func.coalesce(counts.c.stars, 0).desc(), db.func.lower(db.func.json_extract(Sheet.metadata_json, '$.title')), Sheet.id).limit`, `db.select(Sheet.metadata_json).outerjoin(counts, counts.c.file_id == Sheet.id).order_by`, `db.select(Sheet.metadata_json).outerjoin`, `db.func.coalesce(counts.c.stars, 0).desc`, `db.func.coalesce`, `db.func.lower`, `db.func.json_extract`

Return sites · [L37](../../internal/utils/catalogue.py#L37)

#### [find_sheet(file_id)](../../internal/utils/catalogue.py#L40)

Calls in the body · `read_metadata`

Return sites · [L41](../../internal/utils/catalogue.py#L41)

#### [public_sheet_view(meta)](../../internal/utils/catalogue.py#L44)

Calls in the body · `public_metadata`

Return sites · [L45](../../internal/utils/catalogue.py#L45)

#### [sheet_size_bytes(meta)](../../internal/utils/catalogue.py#L48)

Calls in the body · `db.session.query(Sheet.size).filter_by(id=meta['id']).scalar`, `db.session.query(Sheet.size).filter_by`, `db.session.query`

Return sites · [L49](../../internal/utils/catalogue.py#L49)

### [internal/utils/commentaires.py](../../internal/utils/commentaires.py)

Sheet comments, audience checks, exclusive claims, and resolution. A handler can remove a comment after saving a correction to the sheet. Audience keys are shared with the stored data and API.

#### [_maintenant()](../../internal/utils/commentaires.py#L20)

Calls in the body · `datetime.now(timezone.utc).replace`, `datetime.now`

Return sites · [L21](../../internal/utils/commentaires.py#L21)

#### [_equipe(user)](../../internal/utils/commentaires.py#L24)

Return sites · [L25](../../internal/utils/commentaires.py#L25)

#### [_auteur_fiche(meta)](../../internal/utils/commentaires.py#L28)

Calls in the body · `meta.get`, `isinstance`

Return sites · [L30](../../internal/utils/commentaires.py#L30)

#### [peut_voir(user, comment, auteur_fiche)](../../internal/utils/commentaires.py#L33)

Check whether this account can read the comment. The auteur audience includes all students.

Calls in the body · `_equipe`

Return sites · [L36](../../internal/utils/commentaires.py#L36), [L38](../../internal/utils/commentaires.py#L38), [L40](../../internal/utils/commentaires.py#L40), [L42](../../internal/utils/commentaires.py#L42), [L43](../../internal/utils/commentaires.py#L43)

#### [_peut_suivre(user, auteur_fiche)](../../internal/utils/commentaires.py#L46)

Allow the sheet author or a staff member to claim a comment.

Return sites · [L49](../../internal/utils/commentaires.py#L49), [L51](../../internal/utils/commentaires.py#L51), [L52](../../internal/utils/commentaires.py#L52)

#### [_responsable_actif(handler_id)](../../internal/utils/commentaires.py#L55)

Calls in the body · `db.session.get`

Return sites · [L57](../../internal/utils/commentaires.py#L57), [L60](../../internal/utils/commentaires.py#L60), [L62](../../internal/utils/commentaires.py#L62), [L63](../../internal/utils/commentaires.py#L63)

#### [peut_prendre(user, comment, auteur_fiche)](../../internal/utils/commentaires.py#L66)

Calls in the body · `_peut_suivre`, `peut_voir`

Return sites · [L67](../../internal/utils/commentaires.py#L67)

#### [peut_retirer(user, comment, auteur_fiche)](../../internal/utils/commentaires.py#L75)

Check whether the handler has edited the sheet after taking the comment.

Calls in the body · `_peut_suivre`, `peut_voir`, `bool`

Return sites · [L77](../../internal/utils/commentaires.py#L77)

#### [peut_valider(user, comment, auteur_fiche)](../../internal/utils/commentaires.py#L86)

Allow the handler to validate or the owner to take over if the handler is unavailable.

Calls in the body · `_equipe`, `peut_voir`, `_responsable_actif`

Return sites · [L89](../../internal/utils/commentaires.py#L89), [L91](../../internal/utils/commentaires.py#L91), [L93](../../internal/utils/commentaires.py#L93), [L94](../../internal/utils/commentaires.py#L94)

#### [_presenter(comment, user, auteur_fiche)](../../internal/utils/commentaires.py#L97)

Calls in the body · `db.session.get`, `_iso`, `peut_prendre`, `peut_valider`, `peut_retirer`

Return sites · [L104](../../internal/utils/commentaires.py#L104)

#### [lister(user, file_id)](../../internal/utils/commentaires.py#L119)

Calls in the body · `find_sheet`, `_auteur_fiche`, `Comment.query.filter_by(file_id=file_id).order_by(Comment.created_at.asc()).all`, `Comment.query.filter_by(file_id=file_id).order_by`, `Comment.query.filter_by`, `Comment.created_at.asc`, `_presenter`, `peut_voir`

Return sites · [L122](../../internal/utils/commentaires.py#L122), [L134](../../internal/utils/commentaires.py#L134)

#### [publier(user, file_id, body, audience)](../../internal/utils/commentaires.py#L137)

Calls in the body · `find_sheet`, `clean_text`, `Comment.query.filter_by(file_id=file_id, author_id=user.id).count`, `Comment.query.filter_by`, `_maintenant`, `timedelta`, `Comment.query.filter(Comment.author_id == user.id, Comment.created_at >= seuil).count`, `Comment.query.filter`, `Comment`, `db.session.add`, `db.session.commit`, `_presenter`

Return sites · [L140](../../internal/utils/commentaires.py#L140), [L142](../../internal/utils/commentaires.py#L142), [L145](../../internal/utils/commentaires.py#L145), [L149](../../internal/utils/commentaires.py#L149), [L156](../../internal/utils/commentaires.py#L156), [L172](../../internal/utils/commentaires.py#L172)

#### [prendre(user, file_id, comment_id)](../../internal/utils/commentaires.py#L175)

Claim a comment so only one assignment can succeed.

Calls in the body · `is_uuid`, `find_sheet`, `db.session.get`, `_auteur_fiche`, `peut_voir`, `_peut_suivre`, `_presenter`, `db.session.execute`, `update(Comment).where(Comment.id == comment_id, Comment.file_id == file_id, Comment.status == 'ouvert', Comment.handler_id.is_(None)).values`, `update(Comment).where`, `update`, `Comment.handler_id.is_`

Return sites · [L178](../../internal/utils/commentaires.py#L178), [L181](../../internal/utils/commentaires.py#L181), [L185](../../internal/utils/commentaires.py#L185), [L187](../../internal/utils/commentaires.py#L187), [L189](../../internal/utils/commentaires.py#L189), [L191](../../internal/utils/commentaires.py#L191), [L207](../../internal/utils/commentaires.py#L207), [L208](../../internal/utils/commentaires.py#L208)

#### [valider(user, file_id, comment_id)](../../internal/utils/commentaires.py#L211)

Calls in the body · `is_uuid`, `find_sheet`, `db.session.get`, `_auteur_fiche`, `peut_voir`, `peut_valider`, `_maintenant`, `update(Comment).where`, `update`, `filtre.where`, `_responsable_actif`, `db.session.execute`

Return sites · [L213](../../internal/utils/commentaires.py#L213), [L216](../../internal/utils/commentaires.py#L216), [L220](../../internal/utils/commentaires.py#L220), [L223](../../internal/utils/commentaires.py#L223), [L224](../../internal/utils/commentaires.py#L224), [L241](../../internal/utils/commentaires.py#L241), [L250](../../internal/utils/commentaires.py#L250), [L251](../../internal/utils/commentaires.py#L251)

#### [retirer(user, file_id, comment_id)](../../internal/utils/commentaires.py#L254)

Remove a claimed comment after its handler edits the sheet.

Calls in the body · `is_uuid`, `find_sheet`, `db.session.get`, `_auteur_fiche`, `peut_voir`, `_peut_suivre`, `Comment.query.filter(Comment.id == comment_id, Comment.file_id == file_id, Comment.handler_id == user.id, Comment.corrected.is_(True), Comment.status.in_(('pris', 'valide'))).delete`, `Comment.query.filter`, `Comment.corrected.is_`, `Comment.status.in_`, `db.session.commit`

Return sites · [L257](../../internal/utils/commentaires.py#L257), [L260](../../internal/utils/commentaires.py#L260), [L264](../../internal/utils/commentaires.py#L264), [L266](../../internal/utils/commentaires.py#L266), [L268](../../internal/utils/commentaires.py#L268), [L279](../../internal/utils/commentaires.py#L279), [L280](../../internal/utils/commentaires.py#L280)

### [internal/utils/etoiles.py](../../internal/utils/etoiles.py)

Sheet stars. The public count hides individual voters and only exposes the signed-in user’s own vote.

#### [_maintenant()](../../internal/utils/etoiles.py#L12)

Calls in the body · `datetime.now(timezone.utc).replace`, `datetime.now`

Return sites · [L13](../../internal/utils/etoiles.py#L13)

#### [compter(file_ids)](../../internal/utils/etoiles.py#L16)

Return star counts by sheet ID, using zero for unknown IDs.

Calls in the body · `is_uuid`, `db.session.query(Star.file_id, db.func.count(Star.id)).filter(Star.file_id.in_(identifiants)).group_by(Star.file_id).all`, `db.session.query(Star.file_id, db.func.count(Star.id)).filter(Star.file_id.in_(identifiants)).group_by`, `db.session.query(Star.file_id, db.func.count(Star.id)).filter`, `db.session.query`, `db.func.count`, `Star.file_id.in_`

Return sites · [L20](../../internal/utils/etoiles.py#L20), [L27](../../internal/utils/etoiles.py#L27)

#### [deja_etoilees(user_id, file_ids)](../../internal/utils/etoiles.py#L30)

Return the requested IDs that this account has starred.

Calls in the body · `is_uuid`, `set`, `Star.query.filter(Star.user_id == user_id, Star.file_id.in_(identifiants)).with_entities(Star.file_id).all`, `Star.query.filter(Star.user_id == user_id, Star.file_id.in_(identifiants)).with_entities`, `Star.query.filter`, `Star.file_id.in_`

Return sites · [L34](../../internal/utils/etoiles.py#L34), [L40](../../internal/utils/etoiles.py#L40)

#### [annotate_stars(fiches, user)](../../internal/utils/etoiles.py#L43)

Add public star counts and the current account’s selection.

Calls in the body · `fiche.get`, `is_uuid`, `compter`, `deja_etoilees`, `set`, `int`, `comptes.get`

Return sites · [L52](../../internal/utils/etoiles.py#L52)

#### [nombre_pour(file_id)](../../internal/utils/etoiles.py#L55)

Calls in the body · `int`, `compter([file_id]).get`, `compter`

Return sites · [L56](../../internal/utils/etoiles.py#L56)

#### [basculer(user, file_id)](../../internal/utils/etoiles.py#L59)

Toggle the account’s star and return response data or an error.

Calls in the body · `find_sheet`, `Star.query.filter_by(user_id=user.id, file_id=file_id).first`, `Star.query.filter_by`, `db.session.delete`, `db.session.commit`, `nombre_pour`, `db.session.add`, `Star`, `_maintenant`, `db.session.rollback`

Return sites · [L62](../../internal/utils/etoiles.py#L62), [L68](../../internal/utils/etoiles.py#L68), [L75](../../internal/utils/etoiles.py#L75), [L76](../../internal/utils/etoiles.py#L76)

#### [_courte(meta, etoiles)](../../internal/utils/etoiles.py#L79)

Calls in the body · `public_sheet_view`

Return sites · [L81](../../internal/utils/etoiles.py#L81)

#### [classement()](../../internal/utils/etoiles.py#L92)

Return the overall winner and each subject’s highest-rated sheets. Ties within a subject are preserved. The overall result is ordered by title and ID.

Calls in the body · `all_sheet_metadata`, `compter`, `sum`, `comptes.values`, `int`, `comptes.get`, `par_matiere.setdefault(meta.get('matiere') or '', []).append`, `par_matiere.setdefault`, `meta.get`, `sorted`, `max`, `_courte`

Return sites · [L119](../../internal/utils/etoiles.py#L119)

### [internal/utils/files.py](../../internal/utils/files.py)

Publish, edit, and download SQLite-backed sheets.

#### [location_cache(metadata)](../../internal/utils/files.py#L15)

Return sites · [L16](../../internal/utils/files.py#L16)

#### [public_metadata(metadata)](../../internal/utils/files.py#L19)

Calls in the body · `metadata.get`

Return sites · [L20](../../internal/utils/files.py#L20)

#### [_sheet(file_id)](../../internal/utils/files.py#L26)

Calls in the body · `is_uuid`, `db.session.get`

Return sites · [L27](../../internal/utils/files.py#L27)

#### [read_metadata(file_id)](../../internal/utils/files.py#L30)

Calls in the body · `_sheet`

Return sites · [L32](../../internal/utils/files.py#L32)

#### [files_from_cache(file_ids)](../../internal/utils/files.py#L35)

Calls in the body · `list`, `dict.fromkeys`, `is_uuid`, `Sheet.query.filter`, `Sheet.id.in_`, `public_metadata`

Return sites · [L38](../../internal/utils/files.py#L38)

#### [owner_of(file_id)](../../internal/utils/files.py#L41)

Calls in the body · `is_uuid`, `error_response`, `_sheet`, `db.session.get`

Return sites · [L43](../../internal/utils/files.py#L43), [L46](../../internal/utils/files.py#L46), [L49](../../internal/utils/files.py#L49), [L50](../../internal/utils/files.py#L50)

#### [_metadata(file_id, user, category, title, description, filename, original)](../../internal/utils/files.py#L53)

Return sites · [L55](../../internal/utils/files.py#L55)

#### [_commit()](../../internal/utils/files.py#L62)

Calls in the body · `db.session.commit`, `db.session.rollback`, `current_app.logger.exception`, `jsonify`

Return sites · [L68](../../internal/utils/files.py#L68), [L69](../../internal/utils/files.py#L69)

#### [store_upload(user, subject, school_class, speciality, storage, title, description)](../../internal/utils/files.py#L72)

Calls in the body · `valid_category`, `jsonify`, `clean_text`, `str`, `uuid.uuid4`, `stored_name`, `storage.read`, `_metadata`, `secure_filename`, `db.session.add`, `Sheet`, `len`

Return sites · [L75](../../internal/utils/files.py#L75), [L78](../../internal/utils/files.py#L78), [L80](../../internal/utils/files.py#L80), [L84](../../internal/utils/files.py#L84), [L87](../../internal/utils/files.py#L87), [L95](../../internal/utils/files.py#L95)

#### [update_file(owner, file_id, form, storage, acteur=None)](../../internal/utils/files.py#L98)

Calls in the body · `can_manage_sheet`, `jsonify`, `_sheet`, `valid_category`, `form.get`, `clean_text`, `stored_name`, `storage.read`, `len`, `secure_filename`, `_metadata`, `location_cache`

Return sites · [L100](../../internal/utils/files.py#L100), [L103](../../internal/utils/files.py#L103), [L106](../../internal/utils/files.py#L106), [L109](../../internal/utils/files.py#L109), [L115](../../internal/utils/files.py#L115), [L118](../../internal/utils/files.py#L118), [L133](../../internal/utils/files.py#L133)

#### [remove_file(acteur, file_id)](../../internal/utils/files.py#L136)

Calls in the body · `owner_of`, `can_manage_sheet`, `jsonify`, `Star.query.filter_by(file_id=file_id).delete`, `Star.query.filter_by`, `Comment.query.filter_by(file_id=file_id).delete`, `Comment.query.filter_by`, `(owner.uploaded_metadatas or {}).items`, `db.session.delete`, `_sheet`, `_commit`

Return sites · [L139](../../internal/utils/files.py#L139), [L141](../../internal/utils/files.py#L141), [L147](../../internal/utils/files.py#L147)

#### [resolve_download(subject, school_class, speciality, file_id)](../../internal/utils/files.py#L150)

Calls in the body · `is_uuid`, `jsonify`, `_sheet`, `secure_filename`, `location_cache`

Return sites · [L152](../../internal/utils/files.py#L152), [L155](../../internal/utils/files.py#L155), [L157](../../internal/utils/files.py#L157)

#### [remember_download(user, file_id, cache)](../../internal/utils/files.py#L160)

Calls in the body · `db.session.commit`

Return sites · [L162](../../internal/utils/files.py#L162)

### [internal/utils/http.py](../../internal/utils/http.py)

Shared HTTP helpers. HTML navigation and JSON API callers receive errors in their requested format.

#### [wants_html()](../../internal/utils/http.py#L8)

Identify HTML navigation rather than an API request.

Calls in the body · `request.path.startswith`, `request.headers.get`

Return sites · [L11](../../internal/utils/http.py#L11), [L14](../../internal/utils/http.py#L14), [L16](../../internal/utils/http.py#L16)

#### [error_response(message, status)](../../internal/utils/http.py#L19)

Return a readable HTML or JSON error response.

Calls in the body · `wants_html`, `render_template`, `jsonify`

Return sites · [L22](../../internal/utils/http.py#L22), [L23](../../internal/utils/http.py#L23)

#### [safe_next_url(value, default='/accueil')](../../internal/utils/http.py#L26)

Accept only an internal path and prevent external redirects.

Calls in the body · `isinstance`, `value.startswith`, `any`, `ord`

Return sites · [L29](../../internal/utils/http.py#L29), [L31](../../internal/utils/http.py#L31), [L33](../../internal/utils/http.py#L33), [L34](../../internal/utils/http.py#L34)

#### [redirect_to_login()](../../internal/utils/http.py#L37)

Redirect to login and remember the requested page.

Calls in the body · `safe_next_url`, `redirect`, `quote`

Return sites · [L40](../../internal/utils/http.py#L40)

### [internal/utils/i18n.py](../../internal/utils/i18n.py)

Local interface translations. Published content retains its original language.

#### [account_language(user)](../../internal/utils/i18n.py#L18)

Calls in the body · `db.session.get`, `request.cookies.get`, `preferences`

Return sites · [L21](../../internal/utils/i18n.py#L21)

#### [translate(message, language=None)](../../internal/utils/i18n.py#L24)

Calls in the body · `isinstance`, `account_language`, `optional_user`, `CATALOGS.get(language, {}).get`, `CATALOGS.get`

Return sites · [L26](../../internal/utils/i18n.py#L26), [L29](../../internal/utils/i18n.py#L29)

#### [template_language(user)](../../internal/utils/i18n.py#L32)

Calls in the body · `account_language`, `CATALOGS.get`, `catalog_message`

Return sites · [L35](../../internal/utils/i18n.py#L35)

#### [catalog_message(catalog)](../../internal/utils/i18n.py#L38)

Return sites · [L41](../../internal/utils/i18n.py#L41)

#### [catalog_message.message(source)](../../internal/utils/i18n.py#L39)

Calls in the body · `catalog.get`

Return sites · [L40](../../internal/utils/i18n.py#L40)

### [internal/utils/presence.py](../../internal/utils/presence.py)

Track active sessions using the JWT ID, last activity, expiry, and revocation.

#### [_maintenant()](../../internal/utils/presence.py#L13)

Calls in the body · `datetime.now(timezone.utc).replace`, `datetime.now`

Return sites · [L14](../../internal/utils/presence.py#L14)

#### [_depuis_claim(valeur)](../../internal/utils/presence.py#L17)

Convert a token expiry into a naive UTC datetime for SQLite.

Calls in the body · `isinstance`, `valeur.astimezone(timezone.utc).replace`, `valeur.astimezone`, `datetime.fromtimestamp(valeur, timezone.utc).replace`, `datetime.fromtimestamp`, `_maintenant`, `timedelta`

Return sites · [L21](../../internal/utils/presence.py#L21), [L22](../../internal/utils/presence.py#L22), [L24](../../internal/utils/presence.py#L24), [L25](../../internal/utils/presence.py#L25)

#### [_iso(moment)](../../internal/utils/presence.py#L28)

Calls in the body · `moment.astimezone(timezone.utc).replace`, `moment.astimezone`, `moment.isoformat`

Return sites · [L30](../../internal/utils/presence.py#L30), [L33](../../internal/utils/presence.py#L33)

#### [_agent(valeur)](../../internal/utils/presence.py#L36)

Calls in the body · `isinstance`, `valeur.replace('\r', ' ').replace('\n', ' ').strip`, `valeur.replace('\r', ' ').replace`, `valeur.replace`

Return sites · [L38](../../internal/utils/presence.py#L38), [L40](../../internal/utils/presence.py#L40)

#### [open_session(user_id, token, user_agent)](../../internal/utils/presence.py#L43)

Record a newly issued token’s session.

Calls in the body · `decode_token`, `claims.get`, `isinstance`, `_maintenant`, `db.session.add`, `Presence`, `_depuis_claim`, `_agent`, `db.session.commit`

Return sites · [L48](../../internal/utils/presence.py#L48)

#### [close_session(jti)](../../internal/utils/presence.py#L62)

Close a tracked session and ignore an unknown token ID.

Calls in the body · `db.session.get`, `_maintenant`, `db.session.commit`

Return sites · [L65](../../internal/utils/presence.py#L65), [L68](../../internal/utils/presence.py#L68)

#### [revoke_sessions(user_id, sauf_jti=None)](../../internal/utils/presence.py#L74)

Revoke sessions in the caller’s transaction.

Calls in the body · `Presence.query.filter_by`, `sessions.filter`, `sessions.update`

#### [is_session_revoked(jti)](../../internal/utils/presence.py#L82)

Reject revoked sessions and untracked tokens.

Calls in the body · `db.session.get`, `bool`

Return sites · [L85](../../internal/utils/presence.py#L85)

#### [touch_session(jti)](../../internal/utils/presence.py#L88)

Record activity at most once every 30 seconds.

Calls in the body · `db.session.get`, `_maintenant`, `(maintenant - ligne.last_seen).total_seconds`, `db.session.commit`

Return sites · [L91](../../internal/utils/presence.py#L91), [L93](../../internal/utils/presence.py#L93), [L96](../../internal/utils/presence.py#L96), [L99](../../internal/utils/presence.py#L99)

#### [summarize_sessions()](../../internal/utils/presence.py#L104)

Summarize valid sessions and recently revoked, unexpired sessions.

Calls in the body · `_maintenant`, `Presence.query.filter(Presence.expires_at < maintenant).delete`, `Presence.query.filter`, `db.session.commit`, `db.session.query(Presence, User).outerjoin(User, User.id == Presence.user_id).filter(Presence.expires_at >= maintenant).order_by(Presence.last_seen.desc()).all`, `db.session.query(Presence, User).outerjoin(User, User.id == Presence.user_id).filter(Presence.expires_at >= maintenant).order_by`, `db.session.query(Presence, User).outerjoin(User, User.id == Presence.user_id).filter`, `db.session.query(Presence, User).outerjoin`, `db.session.query`, `Presence.last_seen.desc`, `set`, `bool`

Return sites · [L145](../../internal/utils/presence.py#L145)

### [internal/utils/recherche.py](../../internal/utils/recherche.py)

Search sheets or accounts. Active filters narrow results and percent and underscore are literal characters.

#### [_contient(valeur, aiguille)](../../internal/utils/recherche.py#L15)

Calls in the body · `aiguille.casefold`, `(valeur or '').casefold`

Return sites · [L16](../../internal/utils/recherche.py#L16)

#### [_entier(valeur, plafond)](../../internal/utils/recherche.py#L19)

Calls in the body · `isinstance`, `valeur.strip`, `valeur.isdigit`, `int`

Return sites · [L21](../../internal/utils/recherche.py#L21), [L25](../../internal/utils/recherche.py#L25), [L28](../../internal/utils/recherche.py#L28), [L29](../../internal/utils/recherche.py#L29)

#### [search_sheets(args, user)](../../internal/utils/recherche.py#L32)

Return result data or a message and HTTP status.

Calls in the body · `(args.get('q') or '').strip`, `args.get`, `(args.get('matiere') or '').strip`, `(args.get('classe') or '').strip`, `(args.get('specialite') or '').strip`, `(args.get('auteur') or '').strip`, `clean_text`, `segment_ok`, `_entier`, `any`, `all_sheet_metadata`, `public_sheet_view`

Return sites · [L40](../../internal/utils/recherche.py#L40), [L43](../../internal/utils/recherche.py#L43), [L45](../../internal/utils/recherche.py#L45), [L48](../../internal/utils/recherche.py#L48), [L50](../../internal/utils/recherche.py#L50), [L75](../../internal/utils/recherche.py#L75)

#### [search_accounts(args)](../../internal/utils/recherche.py#L78)

Return result data or a message and HTTP status.

Calls in the body · `(args.get('q') or '').strip`, `args.get`, `(args.get('role') or '').strip`, `(args.get('etat') or '').strip`, `clean_text`, `any`, `User.query.order_by(User.username.asc()).all`, `User.query.order_by`, `User.username.asc`, `_contient`, `getattr`, `trouvés.append`

Return sites · [L84](../../internal/utils/recherche.py#L84), [L86](../../internal/utils/recherche.py#L86), [L88](../../internal/utils/recherche.py#L88), [L90](../../internal/utils/recherche.py#L90), [L106](../../internal/utils/recherche.py#L106)

### [internal/utils/security.py](../../internal/utils/security.py)

Validate path segments, user text, and upload extensions before storing or serving documents.

#### [segment_ok(name)](../../internal/utils/security.py#L37)

Check whether the name is a valid course path segment.

Calls in the body · `isinstance`, `_SEGMENT.fullmatch`

Return sites · [L39](../../internal/utils/security.py#L39)

#### [is_uuid(value)](../../internal/utils/security.py#L42)

Accept only a lowercase version 4 UUID in canonical form.

Calls in the body · `isinstance`, `uuid.UUID`, `str`

Return sites · [L45](../../internal/utils/security.py#L45), [L49](../../internal/utils/security.py#L49), [L50](../../internal/utils/security.py#L50)

#### [clean_text(value, max_length)](../../internal/utils/security.py#L53)

Clean a title or description and return None for invalid input.

Calls in the body · `isinstance`, `value.replace('\r\n', '\n').replace('\r', '\n').strip`, `value.replace('\r\n', '\n').replace`, `value.replace`, `len`

Return sites · [L56](../../internal/utils/security.py#L56), [L59](../../internal/utils/security.py#L59), [L60](../../internal/utils/security.py#L60)

#### [extension_allowed(filename)](../../internal/utils/security.py#L63)

Check whether the file extension is allowed.

Calls in the body · `isinstance`, `Path(filename).suffix.lower`, `Path`

Return sites · [L66](../../internal/utils/security.py#L66), [L67](../../internal/utils/security.py#L67)

#### [valid_stored_name(file_id, stored_name)](../../internal/utils/security.py#L70)

Check a stored upload name against its ID and filename restrictions.

Calls in the body · `is_uuid`, `isinstance`, `Path`, `secure_filename`, `stored_name.startswith`, `extension_allowed`

Return sites · [L73](../../internal/utils/security.py#L73), [L75](../../internal/utils/security.py#L75), [L77](../../internal/utils/security.py#L77), [L80](../../internal/utils/security.py#L80), [L82](../../internal/utils/security.py#L82), [L83](../../internal/utils/security.py#L83)

#### [stored_name(file_id, original_filename)](../../internal/utils/security.py#L86)

Build the unique safe storage name or return None for an unsupported filename.

Calls in the body · `secure_filename`, `extension_allowed`, `Path(cleaned).suffix.lower`, `Path`, `len`, `valid_stored_name`

Return sites · [L90](../../internal/utils/security.py#L90), [L96](../../internal/utils/security.py#L96), [L97](../../internal/utils/security.py#L97)

#### [valid_category(subject, school_class, speciality)](../../internal/utils/security.py#L100)

Return the course key if the category exists in the catalog.

Calls in the body · `all`, `segment_ok`, `db.session.get`

Return sites · [L106](../../internal/utils/security.py#L106), [L107](../../internal/utils/security.py#L107)

### [internal/utils/site_config.py](../../internal/utils/site_config.py)

Site settings and monitoring of the data volume.

#### [setting(key, default=None)](../../internal/utils/site_config.py#L16)

Calls in the body · `db.session.get`

Return sites · [L18](../../internal/utils/site_config.py#L18)

#### [set_setting(key, value)](../../internal/utils/site_config.py#L21)

Calls in the body · `insert(SiteSetting).values`, `insert`, `db.session.execute`, `statement.on_conflict_do_update`

#### [preferences()](../../internal/utils/site_config.py#L28)

Calls in the body · `setting`

Return sites · [L29](../../internal/utils/site_config.py#L29)

#### [usage_percent()](../../internal/utils/site_config.py#L32)

Calls in the body · `shutil.disk_usage`

Return sites · [L34](../../internal/utils/site_config.py#L34)

#### [check_storage()](../../internal/utils/site_config.py#L37)

Send one notification per author for each storage pressure episode.

Calls in the body · `usage_percent`, `db.session.execute`, `text`, `preferences`, `setting`, `db.session.query(Sheet.owner_id).join(User, Sheet.owner_id == User.id).filter(User.is_ban.is_(False)).distinct`, `db.session.query(Sheet.owner_id).join(User, Sheet.owner_id == User.id).filter`, `db.session.query(Sheet.owner_id).join`, `db.session.query`, `User.is_ban.is_`, `db.session.add_all`, `Notification`

#### [counted_download(sheet_id)](../../internal/utils/site_config.py#L57)

Calls in the body · `insert(SheetDownload).values`, `insert`, `db.session.execute`, `statement.on_conflict_do_update`

#### [cleanup_candidates()](../../internal/utils/site_config.py#L64)

Order sheets by observed star and download counts.

Calls in the body · `dict`, `db.session.query(Star.file_id, db.func.count()).group_by`, `db.session.query`, `db.func.count`, `Counter`, `set`, `stars.get`, `max`, `downloads.get`, `sorted`

Return sites · [L73](../../internal/utils/site_config.py#L73)

#### [register_config_commands(app)](../../internal/utils/site_config.py#L76)

#### [register_config_commands.verifier_stockage()](../../internal/utils/site_config.py#L78)

Decorators · `app.cli.command('verifier-stockage')`

Calls in the body · `check_storage`, `click.echo`, `usage_percent`, `app.cli.command`

### [internal/utils/site_gate.py](../../internal/utils/site_gate.py)

Owner-controlled site suspension stored in SQLite. Login remains available so the owner can resume the site.

#### [_ouvert()](../../internal/utils/site_gate.py#L23)

Return sites · [L24](../../internal/utils/site_gate.py#L24)

#### [lire_etat()](../../internal/utils/site_gate.py#L27)

Calls in the body · `db.session.get`, `_ouvert`

Return sites · [L29](../../internal/utils/site_gate.py#L29)

#### [definir_suspension(suspendu, username)](../../internal/utils/site_gate.py#L32)

Calls in the body · `lire_etat`, `_ouvert`, `datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace`, `datetime.now(timezone.utc).replace(microsecond=0).isoformat`, `datetime.now(timezone.utc).replace`, `datetime.now`, `insert(SiteSetting).values`, `insert`, `db.session.execute`, `statement.on_conflict_do_update`, `db.session.commit`

Return sites · [L35](../../internal/utils/site_gate.py#L35), [L46](../../internal/utils/site_gate.py#L46)

#### [_date_lisible(iso)](../../internal/utils/site_gate.py#L49)

Calls in the body · `isinstance`, `len`, `jour.split`

Return sites · [L51](../../internal/utils/site_gate.py#L51), [L56](../../internal/utils/site_gate.py#L56), [L58](../../internal/utils/site_gate.py#L58)

#### [_est_proprietaire()](../../internal/utils/site_gate.py#L61)

Check for an active owner session and leave error handling to the caller.

Calls in the body · `verify_jwt_in_request`, `get_jwt`, `claims.get`, `db.session.get`

Return sites · [L71](../../internal/utils/site_gate.py#L71), [L74](../../internal/utils/site_gate.py#L74), [L76](../../internal/utils/site_gate.py#L76)

#### [block_if_site_paused()](../../internal/utils/site_gate.py#L79)

Return Service Unavailable while the site is paused, otherwise let the request through.

Calls in the body · `lire_etat`, `request.path.startswith`, `_est_proprietaire`, `wants_html`, `render_template`, `_date_lisible`, `etat.get`, `jsonify`

Return sites · [L83](../../internal/utils/site_gate.py#L83), [L85](../../internal/utils/site_gate.py#L85), [L87](../../internal/utils/site_gate.py#L87), [L89](../../internal/utils/site_gate.py#L89), [L90](../../internal/utils/site_gate.py#L90)

### [internal/utils/updates.py](../../internal/utils/updates.py)

Persist a redeployment request for the service running on the host.

#### [demander_mise_a_jour()](../../internal/utils/updates.py#L13)

Calls in the body · `insert(SiteSetting).values`, `insert`, `uuid4`, `db.session.execute`, `statement.on_conflict_do_update`, `db.session.commit`

#### [register_update_commands(app)](../../internal/utils/updates.py#L21)

#### [register_update_commands.lire_demande()](../../internal/utils/updates.py#L23)

Decorators · `app.cli.command('demande-mise-a-jour')`

Calls in the body · `db.session.get`, `click.echo`, `app.cli.command`

#### [register_update_commands.terminer_demande(identifiant)](../../internal/utils/updates.py#L30)

Decorators · `app.cli.command('terminer-mise-a-jour')`, `click.argument('identifiant')`

Calls in the body · `db.session.execute`, `db.delete(SiteSetting).where`, `db.delete`, `db.func.json_extract`, `db.session.commit`, `app.cli.command`, `click.argument`

### [internal/utils/users.py](../../internal/utils/users.py)

Public account profiles that omit passwords and internal paths.

#### [public_profile(user, include_status=False)](../../internal/utils/users.py#L4)

Return fields safe for HTML and JSON responses.

Calls in the body · `bool`, `user.created_at.isoformat`

Return sites · [L17](../../internal/utils/users.py#L17)

#### [list_profiles()](../../internal/utils/users.py#L20)

List accounts in username order for management views.

Calls in the body · `User.query.order_by(User.username).all`, `User.query.order_by`, `public_profile`

Return sites · [L25](../../internal/utils/users.py#L25)

### [packaging/launcher.py](../../packaging/launcher.py)

Standalone entry point for Linux executables.

#### [main()](../../packaging/launcher.py#L8)

Calls in the body · `argparse.ArgumentParser`, `parser.add_argument`, `Path`, `os.environ.get`, `parser.parse_args`, `str`, `args.data_dir.resolve`, `app.cli.main`, `ScriptInfo`, `serve`

Return sites · [L21](../../packaging/launcher.py#L21)

### [tests/test_flows.py](../../tests/test_flows.py)

End-to-end checks for pages, authentication, publishing, permissions, and invalid paths. Run with ./venv/bin/python tests/test_flows.py.

#### [verifier(condition, message)](../../tests/test_flows.py#L27)

Calls in the body · `AssertionError`

#### [nettoyer()](../../tests/test_flows.py#L32)

Calls in the body · `_BASE.close`, `Path(_BASE.name).unlink`, `Path`

#### [csrf(client)](../../tests/test_flows.py#L37)

Calls in the body · `client.get_cookie`, `verifier`

Return sites · [L40](../../tests/test_flows.py#L40)

#### [connecter(client, username, password)](../../tests/test_flows.py#L43)

Calls in the body · `client.post`, `verifier`, `reponse.get_json`, `csrf`

Return sites · [L46](../../tests/test_flows.py#L46)

#### [creer_compte(username, role)](../../tests/test_flows.py#L49)

Calls in the body · `User`, `generate_password_hash`, `db.session.add`, `db.session.commit`

Return sites · [L65](../../tests/test_flows.py#L65)

#### [verifier_social(client_owner)](../../tests/test_flows.py#L68)

Test stars, comments, search, and the personal audit using separate clients.

Calls in the body · `app.test_client`, `connecter`, `eleve.post`, `io.BytesIO`, `verifier`, `envoi.get_json`, `anonyme.post`, `pose.get_json`, `retire.get_json`, `eleve2.post`, `deuxieme.get_json`, `eleve.get`

#### [verifier_social.enregistrer(client, entete, prefixe, titre)](../../tests/test_flows.py#L245)

Calls in the body · `client.post`

Return sites · [L246](../../tests/test_flows.py#L246)

#### [verifier_droits()](../../tests/test_flows.py#L364)

Verify that a student cannot access staff areas or remove another account’s sheet.

Calls in the body · `app.test_client`, `connecter`, `modo.post`, `io.BytesIO`, `verifier`, `envoi.get_json`, `eleve.post`, `entree.get_json`, `csrf`, `eleve.get`, `page.location.endswith`, `page.get_data`

#### [verifier_mot_de_passe()](../../tests/test_flows.py#L417)

Verify the required first password change and voluntary changes afterwards.

Calls in the body · `app.app_context`, `creer_compte`, `db.session.commit`, `app.test_client`, `client.post`, `verifier`, `entree.get_json`, `connecter`, `csrf`, `client.get`, `ferme.location.endswith`, `page.get_data`

#### [scenario()](../../tests/test_flows.py#L488)

Calls in the body · `app.test_client`, `client.get`, `verifier`, `accueil.get_data`, `page_legale.get_data`, `racine.location.endswith`, `login_piege.get_data`, `matieres.get_json`, `client.post`, `app.app_context`, `creer_compte`, `connecter`

#### [verifier_comptes_et_signalements()](../../tests/test_flows.py#L758)

Verify account forms, session revocation, and private report images.

Calls in the body · `app.test_client`, `connecter`, `verifier`, `admin.get`, `reporter.post`, `admin.post`, `student.get('/auth/me').get_json`, `student.get`, `app.app_context`, `User.query.filter_by(username='nouvelle').one`, `User.query.filter_by`, `reporter.get`

#### [verifier_import_historique()](../../tests/test_flows.py#L813)

Calls in the body · `tempfile.TemporaryDirectory`, `Path`, `course.mkdir`, `uploads.mkdir`, `(root / 'instance').mkdir`, `str`, `uuid.uuid4`, `path.write_text`, `json.dumps`, `(uploads / stored).write_bytes`, `app.app_context`, `verifier`

#### [verifier_apparence()](../../tests/test_flows.py#L852)

Calls in the body · `app.test_client`, `client.post`, `verifier`, `login.get_json`, `csrf`, `client.get`, `page.get_data`, `choisi.get_json`, `client.get('/accueil').get_data`, `connecter`, `client.get('/auth/me').get_json`, `change.get_json`

#### [verifier_langues()](../../tests/test_flows.py#L877)

Calls in the body · `app.test_client`, `connecter`, `verifier`, `client.post`, `reponse.get_json`, `client.get('/accueil').get_data`, `client.get`, `client.get('/auth/parametres').get_data`, `client.get('/auth/login-page').get_data`, `autre_appareil.get('/auth/me').get_json`, `autre_appareil.get`, `autre_compte.get('/auth/me').get_json`

#### [verifier_catalogues_et_pages()](../../tests/test_flows.py#L904)

Calls in the body · `Path('templates').rglob`, `Path`, `Path('internal/auth').rglob`, `Path('static').glob`, `Path('internal/auth/static').glob`, `ast.literal_eval`, `re.findall`, `file.read_text`, `verifier`, `len`, `app.test_client`, `connecter`

#### [verifier_mises_a_jour()](../../tests/test_flows.py#L941)

Calls in the body · `app.test_client`, `connecter`, `verifier`, `owner.post`, `admin.post`, `app.test_cli_runner`, `cli.invoke(args=['demande-mise-a-jour']).output.strip`, `cli.invoke`, `len`

#### [verifier_communaute_configuration_stockage()](../../tests/test_flows.py#L963)

Calls in the body · `app.app_context`, `creer_compte`, `db.session.commit`, `app.test_client`, `range`, `connecter`, `reporter.post`, `target.get`, `moderator.post`, `target.get('/communaute/messages').get_data`, `reporter.get('/communaute/messages').get_data`, `reporter.get`

## JavaScript

### [static/accueil.js](../../static/accueil.js)

- `updatePublicationVisibility()` — [static/accueil.js](../../static/accueil.js#L15)
- `courseSheetsUrl()` — [static/accueil.js](../../static/accueil.js#L28)
- `loadSheets()` — [static/accueil.js](../../static/accueil.js#L35)

### [static/apparence.js](../../static/apparence.js)

Runs at script load or from an anonymous handler.

### [static/audit.js](../../static/audit.js)

- `formatNumber(valeur)` — [static/audit.js](../../static/audit.js#L7)
- `formatBytes(valeur)` — [static/audit.js](../../static/audit.js#L11)
- `formatByteDetails(valeur)` — [static/audit.js](../../static/audit.js#L26)
- `formatShortDate(iso)` — [static/audit.js](../../static/audit.js#L30)
- `formatDuration(secondes)` — [static/audit.js](../../static/audit.js#L37)
- `formatPercent(part, total)` — [static/audit.js](../../static/audit.js#L45)
- `clearOptions(id)` — [static/audit.js](../../static/audit.js#L50)
- `buildMetricCard(libelle, valeur, detail)` — [static/audit.js](../../static/audit.js#L56)
- `renderTable(colonnes, lignes, vide)` — [static/audit.js](../../static/audit.js#L72)
- `renderList(items, vide)` — [static/audit.js](../../static/audit.js#L110)
- `formatCourse(fiche)` — [static/audit.js](../../static/audit.js#L126)
- `renderSearchResults()` — [static/audit.js](../../static/audit.js#L130)
- `starCount(releve)` — [static/audit.js](../../static/audit.js#L385)
- `renderCharts(site, stockage, comptes, roles, activite, contenu, etoiles)` — [static/audit.js](../../static/audit.js#L389)
- `applyTheme(data, message)` — [static/audit.js](../../static/audit.js#L445)
- `refreshAudit(message)` — [static/audit.js](../../static/audit.js#L451)

### [static/audit_perso.js](../../static/audit_perso.js)

- `formatNumber(valeur)` — [static/audit_perso.js](../../static/audit_perso.js#L6)
- `formatBytes(valeur)` — [static/audit_perso.js](../../static/audit_perso.js#L10)
- `formatShortDate(iso)` — [static/audit_perso.js](../../static/audit_perso.js#L25)
- `clearOptions(id)` — [static/audit_perso.js](../../static/audit_perso.js#L32)
- `buildMetricCard(libelle, valeur, detail)` — [static/audit_perso.js](../../static/audit_perso.js#L38)
- `renderTable(colonnes, lignes, vide)` — [static/audit_perso.js](../../static/audit_perso.js#L54)
- `formatCourse(fiche)` — [static/audit_perso.js](../../static/audit_perso.js#L88)
- `audience(valeur)` — [static/audit_perso.js](../../static/audit_perso.js#L92)
- `auditStatus(valeur, responsable)` — [static/audit_perso.js](../../static/audit_perso.js#L99)
- `renderSearchResults()` — [static/audit_perso.js](../../static/audit_perso.js#L105)

### [static/common.js](../../static/common.js)

- `tr(texte)` — [static/common.js](../../static/common.js#L3)
- `readCookie(nom)` — [static/common.js](../../static/common.js#L9)
- `api(chemin, options)` — [static/common.js](../../static/common.js#L21)
- `showStatus(id, message, type)` — [static/common.js](../../static/common.js#L67)
- `workspaceUrl(role)` — [static/common.js](../../static/common.js#L75)
- `safeDestination(role, chemin)` — [static/common.js](../../static/common.js#L82)
- `roleLabel(role)` — [static/common.js](../../static/common.js#L95)
- `readJson(id)` — [static/common.js](../../static/common.js#L102)
- `audienceLabel(audience)` — [static/common.js](../../static/common.js#L112)
- `commentStatusLabel(commentaire)` — [static/common.js](../../static/common.js#L119)
- `showInlineStatus(zone, texte, type)` — [static/common.js](../../static/common.js#L129)
- `goToLogin()` — [static/common.js](../../static/common.js#L142)
- `buildStarButton(fiche)` — [static/common.js](../../static/common.js#L147)
- `formatLabel(nombre, actif)` — [static/common.js](../../static/common.js#L152)
- `renderComments(fiche, panneau)` — [static/common.js](../../static/common.js#L179)
- `buildCommentsPanel(fiche)` — [static/common.js](../../static/common.js#L339)
- `buildSheetCard(sheet, actions = [])` — [static/common.js](../../static/common.js#L359)
- `deleteSheet(url)` — [static/common.js](../../static/common.js#L441)
- `mountSheetSearch(formulaire, zone, actionsPour)` — [static/common.js](../../static/common.js#L455)
- `searchCriteria()` — [static/common.js](../../static/common.js#L462)
- `renderSearchResults(reponse)` — [static/common.js](../../static/common.js#L472)
- `runSearch()` — [static/common.js](../../static/common.js#L499)
- `scheduleSearch()` — [static/common.js](../../static/common.js#L525)
- `mountCourseSelector(racine, options)` — [static/common.js](../../static/common.js#L555)
- `createSelect(etiquette)` — [static/common.js](../../static/common.js#L567)
- `clearOptions(select, libelle)` — [static/common.js](../../static/common.js#L578)
- `fillOptions(select, noms, libelle)` — [static/common.js](../../static/common.js#L586)
- `onlyAvailableOption(select)` — [static/common.js](../../static/common.js#L602)
- `completeCourse()` — [static/common.js](../../static/common.js#L615)
- `notifySelection()` — [static/common.js](../../static/common.js#L620)
- `loadSpecializations()` — [static/common.js](../../static/common.js#L626)
- `loadGrades()` — [static/common.js](../../static/common.js#L661)
- `renderNavigation()` — [static/common.js](../../static/common.js#L744)
- `closeMenusOnAction()` — [static/common.js](../../static/common.js#L814)
- `initializeCookieNotice()` — [static/common.js](../../static/common.js#L823)

### [static/comptes.js](../../static/comptes.js)

- `render(liste)` — [static/comptes.js](../../static/comptes.js#L12)
- `buildTableCell(texte)` — [static/comptes.js](../../static/comptes.js#L17)
- `buildBadge(texte, classe)` — [static/comptes.js](../../static/comptes.js#L23)
- `addRow(compte)` — [static/comptes.js](../../static/comptes.js#L32)
- `searchCriteria()` — [static/comptes.js](../../static/comptes.js#L139)
- `runSearch()` — [static/comptes.js](../../static/comptes.js#L149)
- `scheduleSearch()` — [static/comptes.js](../../static/comptes.js#L176)

### [static/cookies.js](../../static/cookies.js)

Runs at script load or from an anonymous handler.

### [static/espace.js](../../static/espace.js)

- `fillOptions(zone, fiches, avecActions)` — [static/espace.js](../../static/espace.js#L6)

### [static/graphiques.js](../../static/graphiques.js)

- `renderBarChart(etiquette, valeur, maximum, detail)` — [static/graphiques.js](../../static/graphiques.js#L3)
- `renderRingChart(parts)` — [static/graphiques.js](../../static/graphiques.js#L18)

### [static/modifier.js](../../static/modifier.js)

Runs at script load or from an anonymous handler.

### [static/setup.js](../../static/setup.js)

Runs at script load or from an anonymous handler.

### [static/staff.js](../../static/staff.js)

- `demarrer()` — [static/staff.js](../../static/staff.js#L14)
- `load()` — [static/staff.js](../../static/staff.js#L25)

### [internal/auth/static/login.js](../../internal/auth/static/login.js)

- `openWorkspace(compte, retour)` — [internal/auth/static/login.js](../../internal/auth/static/login.js#L7)

### [internal/auth/static/logout.js](../../internal/auth/static/logout.js)

Runs at script load or from an anonymous handler.

### [internal/auth/static/mot-de-passe.js](../../internal/auth/static/mot-de-passe.js)

Runs at script load or from an anonymous handler.

## HTML and Jinja

### [templates/audit.html](../../templates/audit.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#zone-pilotage`, `#etat-site`, `#bouton-site`, `#bouton-actualiser`, `#bouton-mise-a-jour`, `#statut`, `#onglet-vue`, `#graphiques`, `#onglet-sessions`, `#zone-sessions`, `#onglet-contenu`, `#zone-stockage`, `#zone-comptes`, `#zone-anciennete`, `#zone-activite`, `#zone-auteurs`, `#zone-lecteurs`, `#zone-contenu`, `#zone-matieres`, `#zone-classes`, `#zone-extensions`, `#zone-gros`, `#zone-recentes`, `#zone-vides`, `#zone-orphelins`, `#zone-types`, `#onglet-etoiles`, `#zone-etoiles`, `#zone-etoile-globale`, `#zone-etoiles-matiere`, `#onglet-securite`, `#zone-securite`, `#zone-bloques`, `#zone-bannis`, `#audit-data`
- Scripts · `graphiques.js`, `audit.js`

### [templates/audit_perso.html](../../templates/audit_perso.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#bouton-actualiser`, `#statut`, `#graphique-perso`, `#zone-resume`, `#zone-plus`, `#zone-fiches`, `#zone-commentaires`, `#audit-data`
- Scripts · `graphiques.js`, `audit_perso.js`

### [templates/base.html](../../templates/base.html)

- Jinja · `block titre`, `block main_attributes`, `block contenu`, `block scripts`
- DOM IDs · `#nav-compte`, `#contenu`, `#banniere-cookies`, `#cookies-ok`, `#catalogue-interface`
- Scripts · `common.js`

### [templates/community_moderation.html](../../templates/community_moderation.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/compte_formulaire.html](../../templates/compte_formulaire.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · `#compte-password`, `#aide-mot-de-passe`
- Scripts · scripts loaded by the parent template

### [templates/comptes.html](../../templates/comptes.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#form-recherche`, `#bouton-tous`, `#statut`, `#corps-comptes`, `#comptes-config`, `#comptes-data`
- Scripts · `comptes.js`

### [templates/contact.html](../../templates/contact.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/erreur.html](../../templates/erreur.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/filtres_fiches.html](../../templates/filtres_fiches.html)

- Jinja · fragment with no blocks
- DOM IDs · `#titre-cours`, `#selecteur`, `#titre-recherche`, `#form-recherche`
- Scripts · scripts loaded by the parent template

### [templates/index.html](../../templates/index.html)

- Jinja · `extends base.html`, `block titre`, `block main_attributes`, `block contenu`, `include filtres_fiches.html`, `include resultats_fiches.html`, `block scripts`
- DOM IDs · `#salut`, `#raccourci-publication`, `#publication`, `#invite-connexion`, `#form-envoi`
- Scripts · `accueil.js`

### [templates/legal/confidentialite.html](../../templates/legal/confidentialite.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/legal/cookies.html](../../templates/legal/cookies.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#cookies-oublier`, `#statut`
- Scripts · `cookies.js`

### [templates/legal/licences.html](../../templates/legal/licences.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/legal/mentions.html](../../templates/legal/mentions.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/modifier.html](../../templates/modifier.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#form-modifier`, `#selecteur`, `#statut`, `#fiche-data`
- Scripts · `modifier.js`

### [templates/notifications.html](../../templates/notifications.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/parametres.html](../../templates/parametres.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#form-apparence`, `#statut-apparence`
- Scripts · `apparence.js`

### [templates/report_account.html](../../templates/report_account.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/resultats_fiches.html](../../templates/resultats_fiches.html)

- Jinja · fragment with no blocks
- DOM IDs · `#titre-resultats`, `#statut`, `#fichiers`, `#resultats`
- Scripts · scripts loaded by the parent template

### [templates/setup_account.html](../../templates/setup_account.html)

- Jinja · fragment with no blocks
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/signalements.html](../../templates/signalements.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/site_configuration.html](../../templates/site_configuration.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `include setup_account.html`, `include setup_account.html`, `block scripts`
- DOM IDs · `#setup-accounts`, `#setup-account-template`, `#setup-add-account`
- Scripts · `setup.js`

### [templates/staff_dashboard.html](../../templates/staff_dashboard.html)

- Jinja · `extends base.html`, `block titre`, `block main_attributes`, `block contenu`, `include filtres_fiches.html`, `include resultats_fiches.html`, `block scripts`
- DOM IDs · `#staff-config`
- Scripts · `staff.js`

### [templates/storage.html](../../templates/storage.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · `#usage-disque`
- Scripts · scripts loaded by the parent template

### [templates/suspendu.html](../../templates/suspendu.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`
- DOM IDs · no fixed IDs
- Scripts · scripts loaded by the parent template

### [templates/user_dashboard.html](../../templates/user_dashboard.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#envoyes`, `#telecharges`, `#statut`, `#fiches-data`
- Scripts · `espace.js`

### [internal/auth/login/login.html](../../internal/auth/login/login.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#form-login`, `#statut`, `#login-config`
- Scripts · `login.js`

### [internal/auth/logout/logout.html](../../internal/auth/logout/logout.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#form-sortie`, `#statut`
- Scripts · `logout.js`

### [internal/auth/mot-de-passe/mot-de-passe.html](../../internal/auth/mot-de-passe/mot-de-passe.html)

- Jinja · `extends base.html`, `block titre`, `block contenu`, `block scripts`
- DOM IDs · `#form-mot-de-passe`, `#statut`, `#mot-de-passe-config`
- Scripts · `mot-de-passe.js`

## CSS variables

### [static/style.css](../../static/style.css)

`--encre`, `--encre-douce`, `--papier`, `--carte`, `--ligne`, `--foret`, `--foret-fonce`, `--danger`, `--focus`, `--surface`, `--survol`, `--trait`, `--accent-doux`, `--danger-doux`, `--sur-accent`, `--table-entete`, `--table-alterne`, `--role-eleve`, `--role-modo`, `--role-admin`, `--role-owner`, `--role-encre`, `--ombre`, `--duree`, `--courbe`

### [documentation/style.css](../../documentation/style.css)

`--paper`, `--ink`, `--surface`, `--accent`, `--border`
