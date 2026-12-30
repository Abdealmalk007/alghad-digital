from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import build_v8
count=0
for path in Path('.').rglob('index.html'):
    route='/'+path.as_posix()[:-10]
    if not build_v8.stable_controls(route):continue
    current=path.read_text('utf8')
    if 'V8_NAV_BEGIN' not in current: continue
    first=build_v8.apply(current,route)
    second=build_v8.apply(first,route)
    assert first==second,route
    for marker in ('class="quick-contact"','MORNING_PAGE_SHARE_BEGIN'):
        assert current.count(marker)==first.count(marker)==1,route
    count+=1
print('CONTROLS_BUILD_TWICE_PASS',count)
for route in ("/software/windows/", "/en/software/windows/"):
    page = (Path(route.strip("/")) / "index.html").read_text(encoding="utf8")
    rendered = build_v8.apply(page, route)
    assert rendered == build_v8.apply(rendered, route), route
    assert page.count("MORNING_PAGE_SHARE_BEGIN") == rendered.count("MORNING_PAGE_SHARE_BEGIN") == 1
print("WINDOWS_SHARE_TWO_PASSES_OK")
