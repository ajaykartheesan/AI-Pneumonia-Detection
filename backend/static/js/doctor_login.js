document.getElementById("loginBtn").onclick = async function(){

    const username =
    document.getElementById("username").value;

    const password =
    document.getElementById("password").value;

    const response = await fetch("/doctor_login",{

        method:"POST",

        headers:{
            "Content-Type":"application/json"
        },

        body:JSON.stringify({

            username,
            password

        })

    });

    const data = await response.json();

    if(data.success){

        window.location.href="/doctor";

    }

    else{

        alert("Invalid Username or Password");

    }

}