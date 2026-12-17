"""The six inputs that timing.py and mechanisms.py measure: label and name of the policy test."""
CASES = [("Automatic permit, low risk (Case 2)", "c2_proposal_permit"),
         ("Escalation, high risk (Case 1, first request)", "c1_proposal_escalate"),
         ("Permit after owner approval (Case 1)", "c1_after_human_permit"),
         ("Denial, untrusted destructive action (Case 3)", "c3_proposal_deny"),
         ("Permit after two approvals (destructive)", "destructive_two_person_permits"),
         ("Ordinary read", "ordinary_read_permits")]
