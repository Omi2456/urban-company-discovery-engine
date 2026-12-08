import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

def collect(app_id: str, country: str="in", page: int=1) -> list[dict]:
    """Read Apple's public customer-review RSS feed. Public feed coverage is limited."""
    url=f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/xml"
    response=requests.get(url,timeout=25,headers={"User-Agent":"UC-Discovery-Research/0.1"})
    response.raise_for_status()
    root=ET.fromstring(response.text)
    ns={"im":"http://itunes.apple.com/rss","atom":"http://www.w3.org/2005/Atom"}
    out=[]
    for entry in root.findall("entry"):
        title=entry.findtext("title","")
        content=entry.findtext("content","")
        link=entry.find("link")
        href=link.attrib.get("href","") if link is not None else ""
        review_id=entry.findtext("id","")
        rating=entry.find("im:rating",ns)
        updated=entry.findtext("updated","")
        if not content.strip() or not href: continue
        out.append({"id":"appstore-"+review_id.split("/")[-1],"source":"apple_app_store",
          "source_type":"app_review","source_url":href,"published_at":updated or None,
          "title":title,"text":content,"rating":int(rating.text) if rating is not None and rating.text.isdigit() else None,
          "metadata":{"app_id":app_id,"feed_page":page}})
    return out
