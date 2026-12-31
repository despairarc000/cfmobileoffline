"""Compare only agreed fixture outputs against existing user-authored Python trace."""
import json
import subprocess
import sys
from pathlib import Path
root=Path(__file__).resolve().parent
trace=json.loads((root/'python_reference_trace.json').read_text())
lines=subprocess.check_output([str(root/'phase4_fixture'),'--trace'],text=True).splitlines()
offers=[]
summary=None
for line in lines:
    fields=line.split(',')
    if fields[0]=='offer':
        offers.append([int(fields[1]),fields[2],None if fields[3]=='-' else fields[3]])
    elif fields[0]=='summary':
        summary=list(map(int,fields[1:]))
assert offers==trace['decisions'],(offers,trace['decisions'])
expected=[trace[k] for k in ('visible_episode_count','first_inspected_empty_ms','revealed_cue_ms','first_response_ms','completed_fixture_actions','same_observations_different_truth_samples','paired_decision_differences')]
assert summary==expected,(summary,expected)
print(f'MATCH {len(offers)} offer events and {len(expected)} summary fields; synthetic fixture only')
