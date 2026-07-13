from flask import Flask, request, jsonify
import instaloader

app = Flask(__name__)


# =========================
# INSTALOADER
# =========================

L = instaloader.Instaloader(
    download_pictures=False,
    download_videos=False,
    save_metadata=False,
    quiet=True
)


# =========================
# HOME
# =========================

@app.route("/")
def home():
    return jsonify({
        "status": "Instagram Info API Running",
        "version": "1.0"
    })


# =========================
# PROFILE API
# =========================

@app.route("/api/profile", methods=["GET"])
def profile():

    username = request.args.get("username")

    if not username:
        return jsonify({
            "error": "Username required"
        }), 400

    try:

        profile = instaloader.Profile.from_username(
            L.context,
            username
        )

        data = {
            "username": profile.username,
            "full_name": profile.full_name,
            "followers": profile.followers,
            "following": profile.followees,
            "posts": profile.mediacount,
            "private_account": profile.is_private,
            "verified": profile.is_verified,
            "biography": profile.biography,
            "profile_picture": profile.profile_pic_url
        }

        return jsonify(data)

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =========================
# POST / REEL API
# =========================

@app.route("/api/post", methods=["GET"])
def post():

    url = request.args.get("url")

    if not url:
        return jsonify({
            "error": "Instagram URL required"
        }), 400

    try:

        # Extract shortcode
        if "/reel/" in url:
            shortcode = url.split("/reel/")[1].split("/")[0]
        elif "/p/" in url:
            shortcode = url.split("/p/")[1].split("/")[0]
        else:
            return jsonify({
                "error": "Invalid Instagram URL"
            }), 400

        post = instaloader.Post.from_shortcode(
            L.context,
            shortcode
        )

        data = {
            "owner": post.owner_username,
            "caption": post.caption,
            "likes": post.likes,
            "comments": post.comments,
            "play_count": getattr(post, "video_play_count", "Unavailable"),
            "view_count": getattr(post, "video_view_count", "Unavailable"),
            "is_video": post.is_video,
            "date": str(post.date_utc),
            "post_url": post.url
        }

        if post.is_video:
            data["video_url"] = getattr(post, "video_url", "Unavailable")

        return jsonify(data)

    except Exception as e:

        return jsonify({
            "error": str(e)
        }), 500


# =========================
# RUN SERVER
# =========================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000
    )
