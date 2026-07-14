async function loadAppointments(){

    const response = await fetch("/appointments_data");

    const appointments = await response.json();

    let html = "";

    appointments.forEach(function(appointment,index){

        html += `

        <tr>

            <td>${index+1}</td>

            <td>${appointment.patient_name}</td>

            <td>${appointment.doctor_name}</td>

            <td>${appointment.appointment_date}</td>

            <td>${appointment.appointment_time}</td>

            <td>

                <span class="badge bg-info">

                    ${appointment.status}

                </span>

            </td>

            <td>

                <button
                class="btn btn-success btn-sm"
                onclick="updateStatus(${appointment.id},'Approved')">

                Approve

                </button>

                <button
                class="btn btn-warning btn-sm"
                onclick="updateStatus(${appointment.id},'Rejected')">

                Reject

                </button>

                <button
                class="btn btn-danger btn-sm"
                onclick="deleteAppointment(${appointment.id})">

                Delete

                </button>

            </td>

        </tr>

        `;

    });

    document.getElementById("appointmentTable").innerHTML = html;

}

async function updateStatus(id,status){

    const response = await fetch("/update_appointment",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            id:id,

            status:status

        })

    });

    const data = await response.json();

    alert(data.message);

    loadAppointments();

}

async function deleteAppointment(id){

    if(!confirm("Delete this appointment?")){

        return;

    }

    const response = await fetch("/delete_appointment/"+id,{

        method:"DELETE"

    });

    const data = await response.json();

    alert(data.message);

    loadAppointments();

}

loadAppointments();