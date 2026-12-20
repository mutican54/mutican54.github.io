#!/usr/bin/env python3
# Bilge Kurt Yukleyici: uploads the owner's own video to the owner's channel (YouTube Data API v3).
# Credentials (env): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (owner's OAuth consent).
# Usage: yt_upload.py check | yt_upload.py upload FILE.mp4 "Title" ["Description"] [private|unlisted|public] [thumb.jpg]
import json,os,sys,urllib.request as U,urllib.parse as P,urllib.error as E
API="https://www.googleapis.com"
def token():
	d=P.urlencode({"client_id":os.environ["YT_CLIENT_ID"],"client_secret":os.environ["YT_CLIENT_SECRET"],"refresh_token":os.environ["YT_REFRESH_TOKEN"],"grant_type":"refresh_token"}).encode()
	return json.load(U.urlopen("https://oauth2.googleapis.com/token",d))["access_token"]
def req(url,t,data=None,m="GET",h=None):
	hd={"Authorization":"Bearer "+t};hd.update(h or {})
	return U.urlopen(U.Request(url,data=data,method=m,headers=hd),timeout=600)
def check():
	r=json.load(req(API+"/youtube/v3/channels?part=snippet&mine=true",token()))
	for i in r.get("items",[]):print("Channel:",i["snippet"]["title"],i["id"])
def upload(f,title,desc="",privacy="private",thumb=None):
	t=token();size=os.path.getsize(f)
	meta={"snippet":{"title":title[:100],"description":desc,"categoryId":"27"},"status":{"privacyStatus":privacy,"selfDeclaredMadeForKids":False}}
	r=req(API+"/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",t,json.dumps(meta).encode(),"POST",{"Content-Type":"application/json","X-Upload-Content-Length":str(size),"X-Upload-Content-Type":"video/mp4"})
	loc=r.headers["Location"];sent=0
	with open(f,"rb") as fh:
		while True:
			chunk=fh.read(8<<20)
			try:
				res=json.load(req(loc,t,chunk,"PUT",{"Content-Range":"bytes %d-%d/%d"%(sent,sent+len(chunk)-1,size)}));break
			except E.HTTPError as e:
				if e.code!=308:raise
				sent=int(e.headers["Range"].split("-")[1])+1;fh.seek(sent)
	print("Uploaded: https://youtu.be/"+res["id"],res["status"]["privacyStatus"])
	if thumb:req(API+"/upload/youtube/v3/thumbnails/set?videoId="+res["id"],t,open(thumb,"rb").read(),"POST",{"Content-Type":"image/jpeg"})
if __name__=="__main__":
	a=sys.argv[1:]
	check() if a[0]=="check" else upload(*a[1:])
