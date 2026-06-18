function captureImage(){

    fetch('/capture')
    .then(response => response.text())
    .then(data => {

        alert("Ảnh đã được lưu!");

        location.reload();

    });

}

function clearHistory(){

    if(confirm("Bạn có chắc muốn xóa lịch sử?")){

        fetch('/clear_history')
        .then(response => response.text())
        .then(data => {

            alert("Đã xóa lịch sử!");

            location.reload();

        });

    }

}

function startDetection(){

    fetch('/start_detection')
    .then(response => response.text())
    .then(data => {

        alert("AI đã được bật!");

        location.reload();

    });

}

function stopDetection(){

    fetch('/stop_detection')
    .then(response => response.text())
    .then(data => {

        alert("AI đã được tắt!");

        location.reload();

    });

}