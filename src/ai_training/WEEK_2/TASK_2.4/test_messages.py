"""
10 varied, deliberately messy messages — cycled through to make up the
50 runs. Variety (not just repetition) matters here: it increases the
chance of hitting genuinely different failure shapes from the model,
rather than testing one lucky/unlucky prompt 50 times.
"""

TEST_MESSAGES = [
    "hey it's john here (john.d.smith99@gmail.com), sorry for the late "
    "reply. can we push our call to 03/04? pretty urgent",

    "Hi, this is Priya Nair. Reaching out about rescheduling to next "
    "Thursday the 14th. priya.nair@example.com if anything changes. "
    "Not super urgent, whenever works.",

    "URGENT - need this handled today!! Mike here, mike@company.co, "
    "critical issue with the deployment.",

    "no name given, just need someone to call me back about the invoice "
    "sometime this week, low priority",

    "Sarah Chen (s.chen@acmecorp.io) — can we move Tuesday's sync to "
    "Wednesday instead? Medium priority I'd say.",

    "yo it's dave, forgot to give my email last time lol, this is kind "
    "of important though, maybe a 4 out of 5",

    "This is a formal request from Jennifer Walsh, jwalsh@legalfirm.com, "
    "regarding the contract review due by end of month. High priority.",

    "quick q from tom - tom.b@mail.net - nothing urgent, just whenever, "
    "about the meeting notes from last week",

    "EMERGENCY CONTACT NEEDED - Alex here - alex.p@startup.io - server "
    "is down, this is as critical as it gets",

    "Hello, my name is Robert and I'd like to schedule something for "
    "March 4th if possible, my email is robert@domain.org, somewhat "
    "urgent but not critical",
]