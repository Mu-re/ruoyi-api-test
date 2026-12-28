import requests

class HttpClient:
    def __init__(self,base_url,token=None):
        self.base_url=base_url
        self.session=requests.Session()
        if token:
            self.session.headers["Authorization"] = "Bearer "+token

    def get(self,path,**kwargs):
        return self.session.get(self.base_url+path,**kwargs)

    def post(self,path,**kwargs):
        return self.session.post(self.base_url+path,**kwargs)

    def put(self,path,**kwargs):
        return self.session.put(self.base_url+path,**kwargs)

    def delete(self,path,**kwargs):
        return self.session.delete(self.base_url+path,**kwargs)

    def close(self):
        self.session.close()