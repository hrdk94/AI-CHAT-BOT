from flask import Flask, render_template, request, jsonify
from university_db import UNIVERSITY_DB

app = Flask(__name__)

# Memory to store last mentioned university per session
last_university = {"name": None}

def find_university_in_message(msg):
    """Find which university is being mentioned in the message."""
    msg = msg.lower()
    for uni_name in UNIVERSITY_DB.keys():
        if uni_name in msg:
            return uni_name
    return None


def generate_response(user_message):
    user_message = user_message.lower().strip()
    uni_name = find_university_in_message(user_message)

    # Update memory if a new university is mentioned
    if uni_name:
        last_university["name"] = uni_name
    else:
        uni_name = last_university["name"]

    # No university context yet
    if not uni_name:
        return "❌ Please mention a university name first. Example: 'Tell me about DIT University'."

    uni_data = UNIVERSITY_DB[uni_name]

    # Handle specific queries
    if "course" in user_message or "program" in user_message:
        return (
            f"🎓 **Courses & Programs at {uni_name.title()}:**\n"
            f"{', '.join(uni_data['keywords'])}\n\n"
            f"📚 More info: {uni_data['courses_url']}"
        )
    elif "fee" in user_message or "cost" in user_message or "price" in user_message:
        return f"💰 **Fee Structure:** You can view detailed fee information here: {uni_data['fees_url']}"
    elif "admission" in user_message or "apply" in user_message:
        return f"📝 **Admissions Info:** Visit {uni_data['admissions_url']} for eligibility and process details."
    elif "rank" in user_message or "ranking" in user_message:
        return f"🏆 **Ranking:** {uni_data['ranking']}"
    elif "website" in user_message or "official" in user_message:
        return f"🌐 **Official Website:** {uni_data['website']}"
    else:
        return (
            f"🎓 **{uni_name.title()}** — located in {uni_data['country']}.\n\n"
            f"🌐 Website: {uni_data['website']}\n"
            f"📚 Courses: {', '.join(uni_data['keywords'])}\n"
            f"📝 Admissions: {uni_data['admissions_url']}\n"
            f"💰 Fees: {uni_data['fees_url']}\n"
            f"🏆 Ranking: {uni_data['ranking']}\n\n"
            f"You can ask about courses, fees, admissions, or ranking!"
        )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    user_input = request.form.get("question", "")
    if not user_input.strip():
        return jsonify({"answer": "⚠️ Please enter a question."})
    answer = generate_response(user_input)
    return jsonify({"answer": answer})


if __name__ == "__main__":
    app.run(debug=True)
