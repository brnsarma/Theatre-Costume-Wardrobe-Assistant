class ConversationMemory:

    def __init__(self):

        self.last_actor = None
        self.last_costume = None
        self.last_scene = None
        self.last_intent = None

        self.last_assignments = []

    def update_actor(self, actor):
        self.last_actor = actor

    def update_costume(self, costume):
        self.last_costume = costume

    def update_scene(self, scene):
        self.last_scene = scene

    def update_intent(self, intent):
        self.last_intent = intent

    def update_assignments(self, assignments):
        self.last_assignments = assignments

    def get_actor(self):
        return self.last_actor

    def get_costume(self):
        return self.last_costume

    def get_scene(self):
        return self.last_scene

    def get_intent(self):
        return self.last_intent

    def get_assignments(self):
        return self.last_assignments