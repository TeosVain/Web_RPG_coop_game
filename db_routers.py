

# class MultiDBRouter:
#     def db_for_read(self, model, **hints):
#         if model._meta.app_label == 'app_users':
#             return 'users'  # User DB
#         return 'default'   # Game DB

#     def db_for_write(self, model, **hints):
#         if model._meta.app_label == 'app_users':
#             return 'users'
#         return 'default'

#     def allow_migrate(self, db, app_label, **hints):
#         if app_label == 'app_users':
#             return db == 'users'
#         return db == 'default'
