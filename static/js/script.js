// ===== SIDEBAR =====
document.addEventListener("DOMContentLoaded", function () {

    const menuBtn = document.getElementById('menuBtn');
    const sidebar = document.getElementById('sidebar');
    const closeBtn = document.getElementById('closeSidebar');
    const overlay = document.getElementById('overlay');

    if (menuBtn && sidebar && closeBtn && overlay) {

        menuBtn.addEventListener('click', () => {
            sidebar.classList.add('active');
            overlay.classList.add('active');
        });

        closeBtn.addEventListener('click', () => {
            sidebar.classList.remove('active');
            overlay.classList.remove('active');
        });

        overlay.addEventListener('click', () => {
            sidebar.classList.remove('active');
            overlay.classList.remove('active');
        });

    }

});

// ===== MODAL REPORTES =====
document.addEventListener("DOMContentLoaded", () => {

    const filas = document.querySelectorAll(".row-click");
    const modal = document.getElementById("modalReporte");
    const cerrar = document.getElementById("cerrarModal");

    const mId = document.getElementById("m-id");
    const mDep = document.getElementById("m-dep");
    const mMaq = document.getElementById("m-maq");
    const mContenido = document.getElementById("m-contenido");

    if (modal && cerrar) {

        filas.forEach(fila => {
            fila.addEventListener("click", () => {
                mId.textContent = fila.dataset.id;
                mDep.textContent = fila.dataset.departamento;
                mMaq.textContent = fila.dataset.maquina;
                mContenido.textContent = fila.dataset.contenido;

                modal.style.display = "block";
            });
        });

        cerrar.onclick = () => modal.style.display = "none";

        window.onclick = (e) => {
            if (e.target === modal) {
                modal.style.display = "none";
            }
        };

    }

});

// ===== ACCESO RESTRINGIDO =====
function accesoRestringido() {
    const msg = document.createElement("div");
    msg.textContent = "Acceso restringido solo para administradores";
    msg.style.position = "fixed";
    msg.style.bottom = "20px";
    msg.style.right = "20px";
    msg.style.background = "#ef4444";
    msg.style.color = "white";
    msg.style.padding = "10px 15px";
    msg.style.borderRadius = "8px";
    msg.style.zIndex = "9999";

    document.body.appendChild(msg);

    setTimeout(() => msg.remove(), 3000);
}

function abrirModal(id, departamento, maquina, contenido) {

    document.getElementById('modalId').innerText = id;
    document.getElementById('modalDepartamento').innerText = departamento;
    document.getElementById('modalMaquina').innerText = maquina;
    document.getElementById('modalContenido').innerText = contenido;

    document.getElementById('modalReporte').style.display = 'block';
}

function cerrarModal() {

    document.getElementById('modalReporte').style.display = 'none';
}

window.onclick = function(event) {

    const modal = document.getElementById('modalReporte');

    if (event.target == modal) {
        modal.style.display = 'none';
    }
}