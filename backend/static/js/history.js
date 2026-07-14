async function loadHistory(){

    const response = await fetch("/patients");

    const patients = await response.json();

    let html = "";

    patients.forEach(function(patient, index){

        let prescription = patient.prescription;

        if(!prescription || prescription.trim() === ""){

            prescription = "Not Available";

        }

        html += `

        <tr>

            <td>${index + 1}</td>

            <td>${patient.name}</td>

            <td>${patient.prediction}</td>

            <td>${patient.risk}</td>

            <td>${prescription}</td>

        </tr>

        `;

    });

    document.getElementById("historyTable").innerHTML = html;

}

loadHistory();