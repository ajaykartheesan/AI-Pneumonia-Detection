async function loadDashboard() {

    const response = await fetch("/patients");

    const patients = await response.json();

    document.getElementById("totalPatients").innerHTML =
        patients.length;

    let pneumonia = 0;
    let normal = 0;

    let high = 0;
    let medium = 0;
    let low = 0;

    let html = "";

    // Clear old charts before creating new ones
    if (window.predictionChart instanceof Chart) {
        window.predictionChart.destroy();
    }

    if (window.riskChart instanceof Chart) {
        window.riskChart.destroy();
    }

    patients.forEach(function(patient, index){

        if(patient.prediction == "Pneumonia")
            pneumonia++;

        if(patient.prediction == "Normal")
            normal++;

        if(patient.risk == "High")
            high++;

        if(patient.risk == "Medium")
            medium++;

        if(patient.risk == "Low")
            low++;

        html += `

        <tr>

            <td>${index + 1}</td>

            <td>${patient.name}</td>

            <td>${patient.prediction}</td>

            <td>${patient.risk}</td>

        </tr>

        `;

    });

    document.getElementById("pneumoniaPatients").innerHTML =
        pneumonia;

    document.getElementById("normalPatients").innerHTML =
        normal;

    document.getElementById("highRiskPatients").innerHTML =
        high;

    document.getElementById("recentPatients").innerHTML =
        html;

    // ---------------- Prediction Pie Chart ----------------

    window.predictionChart = new Chart(

        document.getElementById("predictionChart"),

        {

            type: "pie",

            data: {

                labels: [

                    "Normal",

                    "Pneumonia"

                ],

                datasets: [

                    {

                        data: [

                            normal,

                            pneumonia

                        ],

                        backgroundColor: [

                            "#28a745",

                            "#dc3545"

                        ]

                    }

                ]

            }

        }

    );

    // ---------------- Risk Bar Chart ----------------

    window.riskChart = new Chart(

        document.getElementById("riskChart"),

        {

            type: "bar",

            data: {

                labels: [

                    "Low",

                    "Medium",

                    "High"

                ],

                datasets: [

                    {

                        label: "Patients",

                        data: [

                            low,

                            medium,

                            high

                        ],

                        backgroundColor: [

                            "#28a745",

                            "#ffc107",

                            "#dc3545"

                        ]

                    }

                ]

            },

            options: {

                responsive: true,

                plugins: {

                    legend: {

                        display: false

                    }

                }

            }

        }

    );

}

loadDashboard();