"""Offline tests for cautious headline-derived context."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from home_front_news import brief
class ContextTests(unittest.TestCase):
 def test_patch_delay_does_not_claim_fix_is_available(self):
  text=brief(dict(title_en="Microsoft delays a security patch",source_name="Fixture"),"security",True)
  self.assertNotIn("reports on a security fix",text)
  self.assertIn("available",text)
 def test_ai_context_distinguishes_model_and_privacy(self):
  model=brief(dict(title_en="AI model reaches new benchmark",source_name="Fixture"),"ai",True)
  privacy=brief(dict(title_en="AI privacy settings change",source_name="Fixture"),"ai",True)
  self.assertNotEqual(model,privacy)
  self.assertIn("benchmark",model.lower())
  self.assertIn("data",privacy.lower())
 def test_original_title_fallback_is_interpreted(self):
  text=brief(dict(original_title="Windows end of support notice"),"software",True)
  self.assertIn("future updates",text)
if __name__=="__main__":unittest.main(verbosity=2)
