"""Run browser QA with an isolated, automatically closed static server."""
import http.server,threading,subprocess,functools,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root/'docs'))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 env=dict(os.environ,ATLAS_URL=f'http://127.0.0.1:{server.server_port}/')
 raise SystemExit(subprocess.run(['node','tests/browser.mjs'],cwd=root,env=env).returncode)
finally:server.shutdown();server.server_close()
