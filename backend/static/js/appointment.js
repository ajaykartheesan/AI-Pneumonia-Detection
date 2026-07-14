document.getElementById("bookBtn").onclick = async function(){

    const patientName =
        document.getElementById("patientName").value;

    const doctorName =
        document.getElementById("doctorName").value;

    const appointmentDate =
        document.getElementById("appointmentDate").value;

    const appointmentTime =
        document.getElementById("appointmentTime").value;

    if(
        patientName=="" ||
        appointmentDate=="" ||
        appointmentTime==""
    ){

        alert("Please fill all fields.");

        return;

    }

    const response = await fetch("/book_appointment",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            patient_name:patientName,

            doctor_name:doctorName,

            appointment_date:appointmentDate,

            appointment_time:appointmentTime

        })

    });

    const data = await response.json();

    alert(data.message);

    window.location.href="/history";

}