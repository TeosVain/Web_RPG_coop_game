from drf_spectacular.openapi import AutoSchema

class CustomAutoSchema(AutoSchema):
    def get_tags(self):
        path = self.path

        if path.startswith('/api/v1/auth/'):
            return ['Auth']
        if path.startswith('/api/v1/heroes/'):
            return ['Heroes']
        if path.startswith('/api/v1/maps/'):
            return ['Maps']
        if path.startswith('/api/v1/monsters/'):
            return ['Monsters']
        if path.startswith('/api/v1/scenarios/'):
            return ['Scenarios']
        return ['Other']