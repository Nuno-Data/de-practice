# Behavioral Questions and STAR Stories: Python: check that your story bank covers every theme

stories = {"migration": {"achievement", "deadline", "influence"}, "bad deploy": {"failure", "quality"}, "dashboard debate": {"conflict", "ambiguity"}, "mentoring": {"helping"}}
themes = {"achievement", "failure", "conflict", "ambiguity", "deadline", "influence", "quality", "learning", "helping"}
covered = set().union(*stories.values())
print(sorted(themes - covered))

# Output: ['learning']. One theme has no story yet: prepare one before the interview.
