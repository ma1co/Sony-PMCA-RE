"""Some methods to make HTTP requests"""

from collections import namedtuple
from urllib.parse import *
from urllib.request import *

HttpResponse = namedtuple('HttpResponse', 'url, data, raw_data, headers')

def get(url, data=None, headers=None, cookies=None, auth=None, timeout=30):
 if data:
  url += '?' + urlencode(data)
 return request(url, None, headers, cookies, auth, timeout=timeout)

def post(url, data, headers=None, cookies=None, auth=None, timeout=30):
 return request(url, data, headers, cookies, auth, timeout=timeout)

def request(url, data=None, headers=None, cookies=None, auth=None, timeout=30):
 reqHeaders = dict(headers) if headers else {}
 if cookies:
  reqHeaders['Cookie'] = '; '.join(quote(k) + '=' + quote(v) for (k, v) in cookies.items())
 req = Request(str(url), data, reqHeaders)
 manager = HTTPPasswordMgrWithDefaultRealm()
 if auth:
  manager.add_password(None, req.get_full_url(), auth[0], auth[1])
 handlers = [HTTPBasicAuthHandler(manager), HTTPDigestAuthHandler(manager)]
 try:
  import certifi, ssl
  handlers.append(HTTPSHandler(context=ssl.create_default_context(cafile=certifi.where())))
 except Exception:
  # App engine
  pass
 response = build_opener(*handlers).open(req, timeout=timeout)
 respHeaders = dict(response.headers)
 raw_contents = response.read()
 charset = response.headers.get_content_charset()
 if charset:
  contents = raw_contents.decode(charset)
 else:
  try:
   contents = raw_contents.decode('utf-8')
  except UnicodeDecodeError:
   contents = raw_contents.decode('latin1')
 return HttpResponse(urlparse(response.geturl()), contents, raw_contents, respHeaders)
