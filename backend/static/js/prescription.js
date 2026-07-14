const params = new URLSearchParams(window.location.search);

const patientId = params.get("id");

console.log("Patient ID:", patientId);

// ---------------- Load Patient ----------------

async function loadPatient() {

    const response = await fetch("/patient/" + patientId);

    const patient = await response.json();

    console.log(patient);

    document.getElementById("name").innerHTML =
        patient.name;

    document.getElementById("prediction").innerHTML =
        patient.prediction;

    document.getElementById("risk").innerHTML =
        patient.risk;

    document.getElementById("prescription").value =
        patient.prescription;

}

loadPatient();

// ---------------- Save / Edit Prescription ----------------

document.getElementById("saveBtn").onclick = async function () {

    const prescription =
        document.getElementById("prescription").value;

    const response = await fetch("/save_prescription", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({

            id: patientId,

            prescription: prescription

        })

    });

    const data = await response.json();

    alert(data.message);

    window.location.href = "/doctor";

};

// ---------------- Delete Prescription ----------------

document.getElementById("deleteBtn").onclick = async function () {

    const confirmDelete = confirm(
        "Are you sure you want to delete this prescription?"
    );

    if (!confirmDelete) {
        return;
    }

    const response = await fetch("/delete_prescription", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify({

            id: patientId

        })

    });

    const data = await response.json();

    alert(data.message);

    window.location.href = "/doctor";

};