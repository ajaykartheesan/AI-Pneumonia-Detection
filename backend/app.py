from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image
from utils.gradcam import make_gradcam_heatmap, save_gradcam
from flask import session
import os
import sqlite3
import numpy as np
from datetime import datetime

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)
app.secret_key = "pneumonia_secret"
CORS(app)

MODEL_PATH = os.path.join("models", "final_pneumonia_model.keras")

print("Loading AI Model...")
model = load_model(MODEL_PATH)
print("AI Model Loaded Successfully!")

IMG_SIZE = 224


# ---------------- HTML Pages ----------------

@app.route("/")
def login():
    return render_template("login.html")


@app.route("/patient")
def patient():
    return render_template("patient.html")


@app.route("/doctor")
def doctor():

    if "doctor" not in session:

        return render_template("doctor_login.html")

    return render_template("doctor.html")

@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/result")
def result():
    return render_template("result.html")


@app.route("/prescription")
def prescription():
    return render_template("prescription.html")

@app.route("/history")
def history():
    return render_template("history.html")

@app.route("/appointment")
def appointment():
    return render_template("appointment.html")


@app.route("/appointments")
def appointments():
    return render_template("appointments.html")


@app.route("/doctor_login")
def doctor_login_page():

    return render_template("doctor_login.html")

@app.route("/about")
def about():
    return "This AI system detects Pneumonia using DenseNet121 and Grad-CAM."


# ---------------- GET ALL PATIENTS ----------------

@app.route("/patients")
def patients():

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM patients ORDER BY id ASC")

    rows = cursor.fetchall()

    connection.close()

    patient_list = []

    for row in rows:

        patient_list.append({

            "id": row[0],
            "name": row[1],
            "age": row[2],
            "gender": row[3],
            "prediction": row[4],
            "confidence": row[5],
            "risk": row[6],
            "recommendation": row[7],
            "gradcam": row[8],
            "prescription": row[9]

        })

    return jsonify(patient_list)


# ---------------- GET SINGLE PATIENT ----------------

@app.route("/patient/<int:id>")
def get_patient(id):

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM patients WHERE id=?",
        (id,)
    )

    row = cursor.fetchone()

    connection.close()

    if row is None:
        return jsonify({"error": "Patient Not Found"})

    return jsonify({

        "id": row[0],
        "name": row[1],
        "age": row[2],
        "gender": row[3],
        "prediction": row[4],
        "confidence": row[5],
        "risk": row[6],
        "recommendation": row[7],
        "gradcam": row[8],
        "prescription": row[9]

    })


# ---------------- SAVE PRESCRIPTION ----------------

@app.route("/save_prescription", methods=["POST"])
def save_prescription():

    data = request.get_json()

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE patients SET prescription=? WHERE id=?",
        (
            data["prescription"],
            data["id"]
        )
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Prescription Saved Successfully"
    })

@app.route("/delete_prescription", methods=["POST"])
def delete_prescription():

    data = request.get_json()

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute(
        "UPDATE patients SET prescription='' WHERE id=?",
        (data["id"],)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Prescription Deleted Successfully"
    })
# ---------------- PREDICT ----------------

@app.route("/predict", methods=["POST"])
def predict():

    if "file" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    name = request.form.get("name")
    age = request.form.get("age")
    gender = request.form.get("gender")

    file = request.files["file"]

    upload_folder = "uploads"
    os.makedirs(upload_folder, exist_ok=True)

    upload_path = os.path.join(upload_folder, file.filename)
    file.save(upload_path)

    img = image.load_img(
        upload_path,
        target_size=(IMG_SIZE, IMG_SIZE)
    )

    img_array = image.img_to_array(img)
    img_array = np.expand_dims(img_array, axis=0)

    prediction = model.predict(img_array, verbose=0)

    probability = float(prediction[0][0])

    print("\n" + "=" * 60)
    print("Uploaded File :", file.filename)
    print("Raw Prediction:", prediction)
    print("Probability   :", probability)

    if probability >= 0.5:
        label = "Pneumonia"
        confidence = probability * 100
    else:
        label = "Normal"
        confidence = (1 - probability) * 100

    print("Predicted :", label)
    print("=" * 60 + "\n")

    gradcam_url = None

    try:

        heatmap = make_gradcam_heatmap(
            img_array,
            model,
            "conv5_block16_concat"
        )

        gradcam_folder = os.path.join("static", "gradcam")
        os.makedirs(gradcam_folder, exist_ok=True)

        gradcam_file = "gradcam.jpg"

        gradcam_path = os.path.join(
            gradcam_folder,
            gradcam_file
        )

        save_gradcam(
            upload_path,
            heatmap,
            gradcam_path
        )

        gradcam_url = "/static/gradcam/" + gradcam_file

        print("Grad-CAM Generated Successfully")

    except Exception as e:

        print("Grad-CAM Error :", e)

    # ---------------- Risk ----------------

    if label == "Normal":

        risk = "None"
        recommendation = "No signs of pneumonia detected."

    else:

        if confidence >= 90:

            risk = "High"
            recommendation = "Immediate consultation with a pulmonologist is recommended."

        elif confidence >= 70:

            risk = "Medium"
            recommendation = "Consult a physician for further clinical evaluation."

        else:

            risk = "Low"
            recommendation = "Early signs detected. Please consult a physician."

    # ---------------- SAVE DATABASE ----------------

    connection = sqlite3.connect("database/hospital.db")

    cursor = connection.cursor()

    cursor.execute("""

    INSERT INTO patients
    (
    name,
    age,
    gender,
    prediction,
    confidence,
    risk,
    recommendation,
    gradcam,
    prescription
    )

    VALUES
    (?,?,?,?,?,?,?,?,?)

    """,
    (
        name,
        age,
        gender,
        label,
        round(confidence,2),
        risk,
        recommendation,
        gradcam_url,
        ""
    ))

    connection.commit()
    connection.close()

    print("Patient Saved Successfully")

    return jsonify({

        "prediction": label,
        "confidence": round(confidence,2),
        "risk_level": risk,
        "recommendation": recommendation,
        "gradcam": gradcam_url

    })

# ---------------- DOWNLOAD PDF REPORT ----------------

@app.route("/download_report")
def download_report():

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM patients ORDER BY id DESC LIMIT 1"
    )

    patient = cursor.fetchone()

    connection.close()

    if patient is None:
        return "No patient found."

    os.makedirs("reports", exist_ok=True)

    pdf_path = os.path.join("reports", "Pneumonia_Report.pdf")

    styles = getSampleStyleSheet()

    pdf = SimpleDocTemplate(pdf_path)

    story = []

    story.append(
        Paragraph(
            "<b>AI Pneumonia Detection Report</b>",
            styles["Title"]
        )
    )

    story.append(Paragraph("<br/>", styles["BodyText"]))

    story.append(
        Paragraph(
            f"<b>Patient Name :</b> {patient[1]}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Age :</b> {patient[2]}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Gender :</b> {patient[3]}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Prediction :</b> {patient[4]}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Confidence :</b> {patient[5]}%",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Risk Level :</b> {patient[6]}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Recommendation :</b> {patient[7]}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Doctor Prescription :</b> {patient[9]}",
            styles["BodyText"]
        )
    )

    pdf.build(story)

    return send_file(
        pdf_path,
        as_attachment=True
    )


# ---------------- BOOK APPOINTMENT ----------------

@app.route("/book_appointment", methods=["POST"])
def book_appointment():

    data = request.get_json()

    connection = sqlite3.connect("database/hospital.db")

    cursor = connection.cursor()

    cursor.execute("""

    INSERT INTO appointments
    (
    patient_name,
    doctor_name,
    appointment_date,
    appointment_time,
    status
    )

    VALUES
    (?,?,?,?,?)

    """,
    (

        data["patient_name"],

        data["doctor_name"],

        data["appointment_date"],

        data["appointment_time"],

        "Pending"

    ))

    connection.commit()

    connection.close()

    return jsonify({

        "message":"Appointment Booked Successfully"

    })
# ---------------- GET APPOINTMENTS ----------------

@app.route("/appointments_data")
def appointments_data():

    connection = sqlite3.connect("database/hospital.db")

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM appointments ORDER BY id ASC")

    rows = cursor.fetchall()

    connection.close()

    data=[]

    for row in rows:

        data.append({

            "id":row[0],

            "patient_name":row[1],

            "doctor_name":row[2],

            "appointment_date":row[3],

            "appointment_time":row[4],

            "status":row[5]

        })

    return jsonify(data)



# ---------------- UPDATE APPOINTMENT ----------------

@app.route("/update_appointment", methods=["POST"])
def update_appointment():

    data = request.get_json()

    connection = sqlite3.connect("database/hospital.db")

    cursor = connection.cursor()

    cursor.execute(

        "UPDATE appointments SET status=? WHERE id=?",

        (

            data["status"],

            data["id"]

        )

    )

    connection.commit()

    connection.close()

    return jsonify({

        "message":"Appointment Updated Successfully"

    })


@app.route("/doctor_login",methods=["POST"])
def doctor_login():

    data=request.get_json()

    connection=sqlite3.connect("database/hospital.db")

    cursor=connection.cursor()

    cursor.execute(

        "SELECT * FROM doctors WHERE username=? AND password=?",

        (

            data["username"],
            data["password"]

        )

    )

    doctor=cursor.fetchone()

    connection.close()

    if doctor:

        session["doctor"]=doctor[1]

        return jsonify({"success":True})

    return jsonify({"success":False})

@app.route("/logout")
def logout():

    session.pop("doctor", None)

    return render_template("login.html")

# ---------------- DELETE PATIENT ----------------

@app.route("/delete_patient/<int:id>", methods=["DELETE"])
def delete_patient(id):

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM patients WHERE id=?",
        (id,)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Patient Deleted Successfully"
    })

# ---------------- DELETE APPOINTMENT ----------------

@app.route("/delete_appointment/<int:id>", methods=["DELETE"])
def delete_appointment(id):

    connection = sqlite3.connect("database/hospital.db")
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM appointments WHERE id=?",
        (id,)
    )

    connection.commit()
    connection.close()

    return jsonify({
        "message": "Appointment Deleted Successfully"
    })

if __name__ == "__main__":
    app.run(debug=True)