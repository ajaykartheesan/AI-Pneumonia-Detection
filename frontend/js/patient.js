alert("patient.js loaded");

document.getElementById("predictBtn").onclick = async function () {

    alert("Button Clicked");

    const imageFile = document.getElementById("image").files[0];

    if (!imageFile) {
        alert("Please select an image.");
        return;
    }

    const formData = new FormData();
    formData.append("file", imageFile);

    try {

        alert("Before Fetch");

        const response = await fetch("http://127.0.0.1:5000/predict", {
            method: "POST",
            body: formData
        });

        alert(response.status);

        alert("After Fetch");

        const data = await response.json();

        alert(JSON.stringify(data));

    } catch (err) {

        alert("ERROR");
        alert(err);

    }

};