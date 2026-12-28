import argparse, json
from pathlib import Path
from .contract import Plan, Step
from .core import execute_plan, DeterministicAdapter
from .evidence import result_record
def main():
 p=argparse.ArgumentParser(); p.add_argument("--fixture",default="examples/implement_planner_executor_in_code.json"); p.add_argument("--fail-step",choices=["load","summarize","validate"]); p.add_argument("--timeout-step",choices=["load","summarize","validate"]); a=p.parse_args(); data=json.loads(Path(a.fixture).read_text(encoding="utf-8")); plan=Plan(data["correlation_id"],data["plan_id"],data["revision"],data["owner"],data["scope"],tuple(Step(x["name"],x.get("arguments",{})) for x in data["steps"])); print(json.dumps(result_record(execute_plan(plan,adapter=DeterministicAdapter(a.fail_step,a.timeout_step))),indent=2))
if __name__ == "__main__": main()
