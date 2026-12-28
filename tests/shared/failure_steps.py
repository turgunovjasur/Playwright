"""Find the deepest failed Allure step for both API and browser reports."""


def failure_steps(item, report):
    listener = item.config.pluginmanager.getplugin("allure_listener")
    result = listener.allure_logger.get_test(None) if listener else None
    steps = result.steps if result and report.when == "call" else []
    path = []
    while steps:
        failed = next((step for step in reversed(steps) if step.status in {"failed", "broken"}), None)
        if failed is None:
            break
        path.append(failed.name)
        steps = failed.steps
    return result, path
