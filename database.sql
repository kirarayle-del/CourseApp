CREATE TABLE Роли (
    ID_роли INT PRIMARY KEY,
    Название_роли NVARCHAR(50) NOT NULL
);

CREATE TABLE Формы_обучения (
    ID_формы INT PRIMARY KEY,
    Название_формы NVARCHAR(50) NOT NULL
);

CREATE TABLE Статусы_записи (
    ID_статуса INT PRIMARY KEY,
    Название_статуса NVARCHAR(30) NOT NULL
);

CREATE TABLE Курсы (
    ID_курса INT PRIMARY KEY,
    Название NVARCHAR(200) NOT NULL,
    Программа NVARCHAR(MAX),
    Продолжительность_часов INT NOT NULL CHECK (Продолжительность_часов > 0),
    Стоимость DECIMAL(10,2) CHECK (Стоимость >= 0),
    ID_формы INT NOT NULL
);

CREATE TABLE Преподаватели (
    ID_преподавателя INT PRIMARY KEY,
    ФИО NVARCHAR(150) NOT NULL,
    Ученая_степень NVARCHAR(100),
    Должность NVARCHAR(100),
    Телефон NVARCHAR(20),
    Email NVARCHAR(100) UNIQUE
);

CREATE TABLE Студенты (
    ID_студента INT PRIMARY KEY,
    Фамилия NVARCHAR(50) NOT NULL,
    Имя NVARCHAR(50) NOT NULL,
    Отчество NVARCHAR(50),
    Дата_рождения DATE,
    Паспортные_данные NVARCHAR(100),
    Телефон NVARCHAR(20),
    Email NVARCHAR(100) UNIQUE,
    Место_работы NVARCHAR(200),
    Должность NVARCHAR(100)
);

CREATE TABLE Группы (
    ID_группы INT PRIMARY KEY,
    Название_группы NVARCHAR(100) NOT NULL,
    ID_курса INT NOT NULL,
    ID_преподавателя INT NOT NULL,
    Дата_начала DATE NOT NULL,
    Дата_окончания DATE NOT NULL,
    Вместимость INT NOT NULL CHECK (Вместимость > 0)
);

CREATE TABLE Записи_на_курсы (
    ID_записи INT PRIMARY KEY,
    ID_студента INT NOT NULL,
    ID_группы INT NOT NULL,
    Дата_записи DATE NOT NULL DEFAULT GETDATE(),
    ID_статуса INT NOT NULL
);

CREATE TABLE Занятия (
    ID_занятия INT PRIMARY KEY,
    ID_группы INT NOT NULL,
    Дата_занятия DATE NOT NULL,
    Тема NVARCHAR(200),
    Тип_занятия NVARCHAR(50)
);

CREATE TABLE Посещаемость (
    ID_посещаемости INT PRIMARY KEY,
    ID_занятия INT NOT NULL,
    ID_студента INT NOT NULL,
    Присутствие BIT NOT NULL DEFAULT 1
);

CREATE TABLE Успеваемость (
    ID_успеваемости INT PRIMARY KEY,
    ID_студента INT NOT NULL,
    ID_группы INT NOT NULL,
    Тема_аттестации NVARCHAR(200),
    Оценка NVARCHAR(10),
    Дата_аттестации DATE NOT NULL DEFAULT GETDATE()
);

CREATE TABLE Документы (
    ID_документа INT PRIMARY KEY,
    Номер_документа NVARCHAR(50) NOT NULL UNIQUE,
    ID_студента INT NOT NULL,
    ID_курса INT NOT NULL,
    Дата_выдачи DATE NOT NULL,
    Тип_документа NVARCHAR(50)
);

CREATE TABLE Пользователи (
    ID_пользователя INT PRIMARY KEY,
    Логин NVARCHAR(50) NOT NULL UNIQUE,
    Пароль_hash NVARCHAR(255) NOT NULL,
    ID_роли INT NOT NULL,
    ID_студента INT NULL,
    ID_преподавателя INT NULL,
    Дата_регистрации DATETIME NOT NULL DEFAULT GETDATE(),
    Активен BIT NOT NULL DEFAULT 1
);

CREATE TABLE Журнал_действий (
    ID_записи INT PRIMARY KEY,
    ID_пользователя INT NOT NULL,
    Действие NVARCHAR(200) NOT NULL,
    Дата_время DATETIME NOT NULL DEFAULT GETDATE(),
    IP_адрес NVARCHAR(45),
    Подробности NVARCHAR(MAX)
);