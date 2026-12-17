from sqladmin import Admin

from api.admin.account_admin import register_account_admin
from api.admin.authentication import AdminAuth
from api.admin.integrations_admin import register_integration_admin
from api.admin.organization_admin import register_organization_admin
from api.admin.room_admin import register_rooms_admin
from configs.database import engine
from configs.settings import settings


def configure_admin(app):
    authentication_backend = AdminAuth(secret_key=settings.SECRET_KEY)
    
    admin = Admin(
        app, 
        engine,
        title="Hawk If Admin",
        debug=settings.DEBUG,
        authentication_backend=authentication_backend,
        
    )

    register_account_admin(admin)
    register_organization_admin(admin)
    register_rooms_admin(admin)
    register_integration_admin(admin)