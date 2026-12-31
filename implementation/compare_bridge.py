"""Compare the actually compiled consumer's scripted trace with the old host reference."""
import json, subprocess, sys
from pathlib import Path
p=Path(__file__).resolve().parent
data=json.loads((p/'python_reference_trace.json').read_text())
args=[str(p/'bridge_fixture'),'--trace',str(p/'shown.bin'),str(p/'hidden.bin'),str(p/'mixed.bin')]
lines=subprocess.check_output(args,text=True).splitlines()
offers=[];summary=None
for line in lines:
    fields=line.split(',')
    if fields[0]=='offer':offers.append([int(fields[1]),fields[2],None if fields[3]=='-' else fields[3]])
    elif fields[0]=='summary':summary=list(map(int,fields[1:]))
assert offers==data['decisions'],(offers,data['decisions'])
keys=('visible_episode_count','first_inspected_empty_ms','revealed_cue_ms','first_response_ms','completed_fixture_actions','same_observations_different_truth_samples','paired_decision_differences')
assert summary==[data[k] for k in keys],(summary,data)
print(f'MATCH {len(offers)} offers and {len(keys)} summary fields through actual JS-to-C bridge')
