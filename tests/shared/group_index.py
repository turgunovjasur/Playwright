"""Derive group features, Allure epics and runner paths from each suite's own catalog."""


class GroupIndex:
    def __init__(self, directory, catalog, categories, *, top_level=()):
        self.directory = directory
        self.categories = categories
        self.top_level = top_level
        self.features = {group: title for group, (_, title) in catalog.items()}
        self.category_by_group = {
            group: key for key, (_, groups) in categories.items() for group in groups
        }

    def epic(self, group):
        return self.categories[self.category_by_group[group]][0]

    def runner_path(self, group):
        directory = self.directory
        if group not in self.top_level:
            directory += f"/test_{self.category_by_group[group]}"
        return f"{directory}/runners/test_{group}_runner.py"
