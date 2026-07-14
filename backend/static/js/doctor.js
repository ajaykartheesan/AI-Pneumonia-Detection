let allPatients = [];

// ---------------- Load Patients ----------------

async function loadPatients() {

    const response = await fetch("/patients");

    allPatients = await response.json();

    displayPatients(allPatients);

}

// ---------------- Display Patients ----------------

function displayPatients(patients) {

    let html = "";

    patients.forEach(function(patient, index) {

        let prescriptionStatus = "";

        if (patient.prescription && patient.prescription.trim() !== "") {

            prescriptionStatus =
                '<span class="badge bg-success">Available</span>';

        } else {

            prescriptionStatus =
                '<span class="badge bg-secondary">No Prescription</span>';

        }

        html += `

        <tr>

            <td>${index + 1}</td>

            <td>${patient.name}</td>

            <td>${patient.age}</td>

            <td>${patient.gender}</td>

            <td>${patient.prediction}</td>

            <td>${patient.confidence}%</td>

            <td>${patient.risk}</td>

            <td>${prescriptionStatus}</td>

            <td>

                <button
                    class="btn btn-primary btn-sm"
                    onclick="openPatient(${patient.id})">

                    View

                </button>

                <button
                    class="btn btn-danger btn-sm ms-2"
                    onclick="deletePatient(${patient.id})">

                    Delete

                </button>

            </td>

        </tr>

        `;

    });

    document.getElementById("patientTable").innerHTML = html;

}

// ---------------- Open Prescription ----------------

function openPatient(id) {

    window.location.href = "/prescription?id=" + id;

}

// ---------------- Delete Patient ----------------

async function deletePatient(id) {

    if (!confirm("Are you sure you want to delete this patient?")) {

        return;

    }

    const response = await fetch("/delete_patient/" + id, {

        method: "DELETE"

    });

    const data = await response.json();

    alert(data.message);

    loadPatients();

}

// ---------------- Search ----------------

document.getElementById("searchBox").addEventListener("keyup", function () {

    const search = this.value.toLowerCase();

    const filtered = allPatients.filter(function(patient) {

        return (

            patient.name.toLowerCase().includes(search) ||

            patient.id.toString().includes(search)

        );

    });

    displayPatients(filtered);

});

// ---------------- Initial Load ----------------

loadPatients();