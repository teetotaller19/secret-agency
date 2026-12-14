// Получение элементов формы добавления или редактирования агента
const generateCodenameBtn = document.getElementById("generateCodenameBtn");
const codenameInput = document.getElementById("codename");

// Запрос и подстановка случайного кодового имени агента
async function generateCode() {
    try {
        // Получение случайного кодового имени от backend
        const response = await fetch(generateCodenameBtn.dataset.url, {
            cache: "no-store"
        });

        // Проверка успешности HTTP-запроса
        if (!response.ok) {
            throw new Error(`Error HTTP! Status: ${response.status}`);
        }

        // Преобразование ответа в объект JavaScript
        const data = await response.json();
        // Заполнение поля сгенерированным кодовым именем
        codenameInput.value = data.codename;
    } catch (error) {
        console.error("Error:", error.message);
    }
}

// Обработка нажатия кнопки генерации
generateCodenameBtn.addEventListener("click", generateCode);