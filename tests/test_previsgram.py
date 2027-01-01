# SPDX-License-Identifier: Apache-2.0
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"frameworks"/"previsgram"))
from test_previs import TestPrevis
from previs import fixture
from melies_bridge import inspect

def test_previs_canonical_bridge():
    result=inspect(fixture())
    assert result["canonical_adapter"]=="PASS_STATIC_ONLY"
    assert len(result["shots"])==9
    assert result["provider_submission"]=="BLOCKED"
