"""Black-box HTTP tests; each case gets a fresh server and inventory."""
import concurrent.futures
import json
import unittest
import urllib.request
import urllib.error
from inventory_api import running

BASELINE=False

class APIContract(unittest.TestCase):
    def setUp(self):
        self.context=running(BASELINE)
        self.port=self.context.__enter__()
        self.addCleanup(self.context.__exit__,None,None,None)
    def call(self,path,body=None,method="GET",raw=None):
        data=raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        req=urllib.request.Request(f"http://127.0.0.1:{self.port}"+path,data=data,method=method,
                                   headers={"Content-Type":"application/json"})
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(req,timeout=2) as r:
                self.assertEqual(r.headers.get_content_type(),"application/json")
                return r.status,json.load(r)
        except urllib.error.HTTPError as e:
            with e:return e.code,json.load(e)
    def reserve(self,q,sku="SKU-1"):
        return self.call("/reservations",{"sku":sku,"quantity":q},"POST")
    def stock(self):return self.call("/items/SKU-1")[1]["available"]
    def test_INITIAL_STOCK(self):self.assertEqual(self.stock(),10)
    def test_RESERVE_SUCCESS(self):
        status,obj=self.reserve(3);self.assertEqual(status,201);self.assertEqual(obj["status"],"active");self.assertEqual(self.stock(),7)
    def test_BOUNDARY_ALL_STOCK(self):
        self.assertEqual(self.reserve(10)[0],201);self.assertEqual(self.stock(),0)
    def test_OVER_STOCK(self):
        self.assertEqual(self.reserve(11)[0],409);self.assertEqual(self.stock(),10)
    def test_NEGATIVE_QUANTITY_QA001(self):
        status,_=self.reserve(-2)
        self.assertEqual((status,self.stock()),(400,10))
    def test_ZERO_QUANTITY_QA001(self):
        self.assertEqual(self.reserve(0)[0],400)
    def test_INVALID_TYPE(self):
        self.assertEqual(self.reserve(True)[0],400)
        self.assertEqual(self.reserve("2")[0],400);self.assertEqual(self.stock(),10)
    def test_UNKNOWN_ITEM(self):self.assertEqual(self.reserve(2,"UNKNOWN")[0],404)
    def test_BAD_JSON(self):self.assertEqual(self.call("/reservations",method="POST",raw=b"{bad")[0],400)
    def test_CANCEL_SUCCESS(self):
        _,obj=self.reserve(4);self.assertEqual(self.call(f"/reservations/{obj['id']}/cancel",method="POST")[0],200);self.assertEqual(self.stock(),10)
    def test_CANCEL_REPEAT_QA002(self):
        _,obj=self.reserve(4);path=f"/reservations/{obj['id']}/cancel"
        self.assertEqual(self.call(path,method="POST")[0],200)
        self.assertEqual(self.call(path,method="POST")[0],200)
        self.assertEqual(self.stock(),10)
    def test_UNKNOWN_RESERVATION(self):self.assertEqual(self.call("/reservations/999/cancel",method="POST")[0],404)
    def test_CONCURRENT_RESERVATIONS(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(self.reserve,[6,6]))
        self.assertEqual(sorted(x[0] for x in results),[201,409])
        self.assertEqual(self.stock(),4)

if __name__=="__main__":unittest.main()
