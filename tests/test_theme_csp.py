import base64, hashlib, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import build_contact_security as m
class ThemeCsp(unittest.TestCase):
    def test_exact_and_idempotent(self):
        known=(m.ROOT/'assets/v7-theme.js').read_text(encoding='utf8').strip()
        html='<script id="v7-theme-bootstrap">'+known+'</script>'
        policy=m.authorize_theme_bootstrap(html)
        h="'sha256-"+base64.b64encode(hashlib.sha256(known.encode()).digest()).decode()+"'"
        self.assertEqual(policy,m.CSP_META.replace("script-src 'self'","script-src 'self' "+h,1))
        self.assertEqual(m.authorize_theme_bootstrap(html,policy),policy)
        self.assertNotIn("unsafe-inline",policy.split("script-src-attr")[0])
        for bad in (html+html,html.replace(known,known+'/* altered */')):
            with self.assertRaises(ValueError):m.authorize_theme_bootstrap(bad)
        self.assertEqual(m.authorize_theme_bootstrap('<script>untrusted()</script>'),m.CSP_META)
if __name__=='__main__':unittest.main()
