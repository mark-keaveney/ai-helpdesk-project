from __future__ import annotations
from helpdesk_ai.settings import settings
from helpdesk_ai.data.helpdesk_repo import HelpDeskRepo
from helpdesk_ai.data.testmetrics_repo import TestMetricsRepo

helpdesk = HelpDeskRepo(settings.HelpDeskDbPath)
testmetrics = TestMetricsRepo(settings.TestMetricsDbPath)

helpdesk.init()
testmetrics.init()
