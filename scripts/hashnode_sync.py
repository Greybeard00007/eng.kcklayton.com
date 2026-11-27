#!/usr/bin/env python3
"""
Hashnode Article Syndication Utility for Kirk Keel (@kirk-keel)
Uses the active Hashnode GraphQL API (https://gql-beta.hashnode.com)
"""

import os
import sys
import glob
import json
import re
import urllib.request
import urllib.error

TOKEN = "71f8592e-1fdf-4a53-bf5a-5378dc6fd8ab"
ENDPOINT = "https://gql-beta.hashnode.com"
BLOG_DIR = os.path.expanduser("/home/kirk/projects/eng.kcklayton.com/src/content/blog")

def graphql_request(query, variables=None):
    payload = {"query": query}
    if variables:
        payload["variables"] = variables
    
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": TOKEN,
            "User-Agent": "Astro-Hashnode-Syncer/1.0"
        }
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))

def get_publication_id():
    query = """
    query {
      me {
        publications(first: 5) {
          edges {
            node {
              id
              title
              url
            }
          }
        }
      }
    }
    """
    res = graphql_request(query)
    edges = res.get("data", {}).get("me", {}).get("publications", {}).get("edges", [])
    if edges:
        pub = edges[0]["node"]
        print(f"✓ Found Hashnode Publication: '{pub['title']}' ({pub['url']}) [ID: {pub['id']}]")
        return pub["id"], pub["url"]
    return None, None

def parse_markdown(filepath):
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    frontmatter = {}
    body = content

    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
    if match:
        fm_text, body = match.group(1), match.group(2)
        for line in fm_text.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k == "tags":
                    tags = re.findall(r'["\']([^"\']+)["\']', v)
                    if not tags:
                        tags = [t.strip() for t in v.strip("[]").split(",") if t.strip()]
                    frontmatter[k] = tags
                else:
                    frontmatter[k] = v

    slug = os.path.splitext(os.path.basename(filepath))[0]
    return frontmatter, body, slug

def sanitize_tags(tags):
    out = []
    for t in tags[:5]:
        clean_slug = re.sub(r"[^a-zA-Z0-9-]", "", t.lower().replace(" ", "-"))
        if clean_slug:
            out.append({"name": t.title(), "slug": clean_slug})
    if not out:
        out = [{"name": "Engineering", "slug": "engineering"}, {"name": "AI", "slug": "ai"}]
    return out

def publish_to_hashnode(filepath, pub_id):
    frontmatter, body, slug = parse_markdown(filepath)
    title = frontmatter.get("title", slug.replace("-", " ").title())
    canonical_url = f"https://eng.kcklayton.com/blog/{slug}/"
    subtitle = frontmatter.get("description", "")
    tags = sanitize_tags(frontmatter.get("tags", []))

    full_markdown = (
        f"> *Originally published with interactive math formulas and diagrams at [eng.kcklayton.com]({canonical_url})*\n\n"
        + body
    )

    mutation = """
    mutation PublishPost($input: PublishPostInput!) {
      publishPost(input: $input) {
        post {
          id
          title
          slug
          url
        }
      }
    }
    """

    variables = {
        "input": {
            "publicationId": pub_id,
            "title": title,
            "subtitle": subtitle,
            "contentMarkdown": full_markdown,
            "slug": slug,
            "originalArticleURL": canonical_url,
            "tags": tags
        }
    }

    res = graphql_request(mutation, variables)
    if "errors" in res:
        print(f"Error publishing {slug}: {res['errors']}")
        return None
    post = res.get("data", {}).get("publishPost", {}).get("post", {})
    print(f"✓ Published to Hashnode: '{post.get('title')}'")
    print(f"  Live URL: {post.get('url')}")
    print(f"  Canonical URL: {canonical_url}\n")
    return post

def main():
    pub_id, pub_url = get_publication_id()
    if not pub_id:
        print("\n⚠ No Hashnode publication found yet!")
        print("Please visit https://hashnode.com/onboarding or https://hashnode.com to create your blog (e.g. kirkkeel.hashnode.dev).")
        print("As soon as you choose your blog name/subdomain, run this script again to syndicate all articles!\n")
        sys.exit(1)

    files = sorted(glob.glob(os.path.join(BLOG_DIR, "*.md")))
    print(f"Syndicating {len(files)} articles to {pub_url}...\n")
    for f in files:
        publish_to_hashnode(f, pub_id)

if __name__ == "__main__":
    main()
