document.getElementById("predictBtn").onclick = async function () {

    const name = document.getElementById("name").value;
    const age = document.getElementById("age").value;
    const gender = document.getElementById("gender").value;

    const imageFile = document.getElementById("image").files[0];

    // Validate inputs
    if (name === "" || age === "") {
        alert("Please enter Patient Name and Age.");
        return;
    }

    if (!imageFile) {
        alert("Please select an X-ray image.");
        return;
    }

    const formData = new FormData();

    formData.append("name", name);
    formData.append("age", age);
    formData.append("gender", gender);
    formData.append("file", imageFile);

    try {

        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        // Store patient name separately
        localStorage.setItem("patientName", name);

        // Store complete report data
        const reportData = {

            name: name,
            age: age,
            gender: gender,

            prediction: data.prediction,
            confidence: data.confidence,
            risk: data.risk_level,
            recommendation: data.recommendation,
            gradcam: data.gradcam

        };

        localStorage.setItem(
            "prediction",
            JSON.stringify(reportData)
        );

        window.location.href = "/result";

    } catch (err) {

        alert("Server Error");
        console.log(err);

    }

};