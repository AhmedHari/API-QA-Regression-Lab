"""Execute the same black-box suite against baseline and corrected release."""
import io
import json
from pathlib import Path
import unittest
import test_api


def run(baseline):
    test_api.BASELINE=baseline
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(test_api.APIContract)
    output=io.StringIO()
    result=unittest.TextTestRunner(stream=output,verbosity=2).run(suite)
    return {"release":"deliberately defective baseline" if baseline else "corrected",
            "tests":result.testsRun,"failed":[str(t.id()) for t,_ in result.failures],
            "errors":[str(t.id()) for t,_ in result.errors],"passed":result.testsRun-len(result.failures)-len(result.errors)},output.getvalue()


if __name__=="__main__":
    baseline,btext=run(True);fixed,ftext=run(False)
    print("EXPECTED BASELINE FAILURES\n"+btext+"\nCORRECTED RELEASE\n"+ftext)
    expected={"test_NEGATIVE_QUANTITY_QA001","test_ZERO_QUANTITY_QA001","test_CANCEL_REPEAT_QA002"}
    result={"baseline":baseline,"corrected":fixed,"expected_baseline_failures":sorted(expected),
            "gate_pass":{x.split(".")[-1] for x in baseline["failed"]}==expected and not baseline["errors"] and not fixed["failed"] and not fixed["errors"]}
    Path("regression-result.json").write_text(json.dumps(result,indent=2)+"\n")
    if not result["gate_pass"]:raise SystemExit(1)
