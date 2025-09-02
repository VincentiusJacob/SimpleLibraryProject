
INSERT INTO `Roles` (`RoleID`, `RoleName`) VALUES
(1, 'Admin'),
(2, 'User'); 

INSERT INTO `Categories` (`CategoryID`, `Name`) VALUES
(1, 'Fiksi Ilmiah'), (2, 'Fantasi'), (3, 'Misteri'), (4, 'Thriller'), (5, 'Roman'),
(6, 'Sejarah'), (7, 'Biografi'), (8, 'Pengembangan Diri'), (9, 'Sains Populer'), (10, 'Teknologi'),
(11, 'Horor'), (12, 'Komedi'), (13, 'Petualangan'), (14, 'Puisi'), (15, 'Anak-anak');

INSERT INTO `Publishers` (`PublisherID`, `Name`, `Country`) VALUES
(1, 'Pustaka Aksara', 'Indonesia'), (2, 'Gramedia Pustaka Utama', 'Indonesia'), (3, 'Bentang Pustaka', 'Indonesia'),
(4, 'Mizan Publika', 'Indonesia'), (5, 'Penerbit Haru', 'Indonesia'), (6, 'Penguin Random House', 'United States'),
(7, 'HarperCollins', 'United States'), (8, 'Simon & Schuster', 'United States'), (9, 'Bloomsbury Publishing', 'United Kingdom'),
(10, 'Shueisha', 'Japan');

INSERT INTO `Authors` (`AuthorID`, `Name`, `Biography`) VALUES
(1, 'Tere Liye', 'Penulis produktif asal Indonesia dengan berbagai novel bestseller.'),
(2, 'Andrea Hirata', 'Dikenal melalui novel Laskar Pelangi yang mendunia.'),
(3, 'Dee Lestari', 'Penulis dan penyanyi yang terkenal dengan serial Supernova.'),
(4, 'Eka Kurniawan', 'Novelis Indonesia yang karyanya telah diterjemahkan ke berbagai bahasa.'),
(5, 'J.K. Rowling', 'Penulis seri fantasi legendaris Harry Potter.'),
(6, 'George R.R. Martin', 'Pencipta dunia epik A Song of Ice and Fire.'),
(7, 'Haruki Murakami', 'Novelis Jepang dengan gaya penulisan surealis dan melankolis.'),
(8, 'Agatha Christie', 'Ratu cerita misteri dengan detektif ikonik Hercule Poirot dan Miss Marple.'),
(9, 'Stephen King', 'Master novel horor dan thriller modern.'),
(10, 'Yuuval Noah Harari', 'Sejarawan dan penulis buku sains populer seperti Sapiens.');

INSERT INTO `Users` (`UserID`, `RoleID`, `Username`, `Email`, `Password`, `PhoneNumber`, `RegistrationDate`) VALUES
(1, 1, 'admin_perpus', 'admin@library.com', 'admin123', '081234567890', '2023-01-15 10:00:00'),
(2, 2, 'budi_hartono', 'budi.h@example.com', 'budi123', '081211112222', '2023-02-20 11:30:00'),
(3, 2, 'citra_lestari', 'citra.l@example.com', 'citra456', '081322223333', '2023-03-10 14:00:00'),
(4, 2, 'dewi_sartika', 'dewi.s@example.com', 'dewi789', '081433334444', '2023-04-05 09:45:00'),
(5, 2, 'eko_prasetyo', 'eko.p@example.com', 'eko123', '081544445555', '2023-05-12 18:20:00'),
(6, 2, 'fitri_rahmawati', 'fitri.r@example.com', 'fitri456', '081655556666', '2023-06-18 20:00:00'),
(7, 2, 'gita_permata', 'gita.p@example.com', 'gita789', '081766667777', '2023-07-22 13:10:00'),
(8, 2, 'hendra_wijaya', 'hendra.w@example.com', 'hendra123', '081877778888', '2023-08-30 16:50:00'),
(9, 2, 'indah_cahyani', 'indah.c@example.com', 'indah456', '081988889999', '2023-09-14 11:00:00'),
(10, 2, 'jaya_kusuma', 'jaya.k@example.com', 'jaya789', '082199990000', '2023-10-25 08:30:00');


INSERT INTO `Books` (`BookID`, `ISBN`, `Title`, `CategoryID`, `PublisherID`, `PublicationYear`, `NumPages`, `Description`) VALUES
(1, '9786020332940', 'Bumi', 2, 2, 2016, 440, 'Novel pertama dari serial Bumi oleh Tere Liye.'),
(2, '9789793062792', 'Laskar Pelangi', 6, 3, 2005, 529, 'Kisah inspiratif tentang perjuangan anak-anak Belitung untuk bersekolah.'),
(3, '9789791227175', 'Supernova: Ksatria, Puteri, dan Bintang Jatuh', 1, 1, 2001, 260, 'Kisah pencarian identitas yang kompleks dan filosofis.'),
(4, '9786020325379', 'Cantik Itu Luka', 6, 2, 2002, 537, 'Sebuah epik yang memadukan sejarah, mitos, dan tragedi keluarga.'),
(5, '9780747532743', 'Harry Potter and the Philosopher\'s Stone', 2, 9, 1997, 223, 'Awal mula petualangan penyihir muda Harry Potter di Hogwarts.'),
(6, '9780553103540', 'A Game of Thrones', 2, 6, 1996, 694, 'Pertarungan takhta dan kekuasaan di benua Westeros.'),
(7, '9784103534028', 'Norwegian Wood', 5, 10, 1987, 400, 'Kisah cinta nostalgia yang melankolis di Tokyo pada era 1960-an.'),
(8, '9780007119295', 'And Then There Were None', 3, 7, 1939, 272, 'Sepuluh orang asing terjebak di sebuah pulau dan satu per satu tewas secara misterius.'),
(9, '9780385121675', 'The Shining', 11, 6, 1977, 447, 'Seorang penulis dan keluarganya menghadapi teror di sebuah hotel terpencil yang angker.'),
(10, '9780062316097', 'Sapiens: A Brief History of Humankind', 6, 7, 2011, 464, 'Sebuah penelusuran tentang sejarah umat manusia dari Zaman Batu hingga sekarang.'),
(11, '9786020623377', 'Bulan', 2, 2, 2015, 400, 'Petualangan kedua Raib, Seli, dan Ali di dunia paralel.'),
(12, '9786022914713', 'Gadis Kretek', 6, 2, 2012, 274, 'Pencarian seorang gadis dari masa lalu industri rokok kretek di Indonesia.'),
(13, '9780747542155', 'Harry Potter and the Chamber of Secrets', 2, 9, 1998, 251, 'Harry Potter kembali ke Hogwarts untuk tahun kedua yang penuh bahaya.'),
(14, '9780385490818', 'It', 11, 6, 1986, 1138, 'Sekelompok anak melawan entitas jahat kuno yang meneror kota mereka.'),
(15, '9780062457714', 'Homo Deus: A Brief History of Tomorrow', 9, 7, 2015, 450, 'Sebuah prediksi tentang masa depan umat manusia di era algoritma dan bioteknologi.');

INSERT INTO `BookAuthors` (`BookID`, `AuthorID`) VALUES
(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (7, 7), (8, 8), (9, 9), (10, 10),
(11, 1), (12, 4), (13, 5), (14, 9), (15, 10);

INSERT INTO `BookCopies` (`CopyID`, `BookID`, `Status`) VALUES
(1, 1, 'Available'),
(2, 1, 'On Loan'),   
(3, 1, 'Available'),
(4, 2, 'Available'),
(5, 2, 'Available'),
(6, 3, 'On Loan'),  
(7, 3, 'Available'),
(8, 4, 'Available'),
(9, 4, 'Available'),  
(10, 5, 'Available'),
(11, 5, 'Available'),
(12, 5, 'On Loan'), 
(13, 6, 'Available'),
(14, 6, 'Available'),
(15, 7, 'Available'),
(16, 7, 'Available'),
(17, 8, 'Available'), 
(18, 9, 'Available'),
(19, 9, 'On Loan'),  
(20, 10, 'Available'),
(21, 10, 'Available'),
(22, 11, 'Available'),
(23, 11, 'Available'),
(24, 12, 'Available'), 
(25, 13, 'Available'),
(26, 14, 'Available'),
(27, 15, 'On Loan'),  
(28, 15, 'Available');


INSERT INTO `Loans` (`LoanID`, `UserID`, `CopyID`, `LoanDate`, `DueDate`, `ReturnDate`, `Status`) VALUES
(1, 2, 17, '2025-08-01 10:00:00', '2025-08-08 00:00:00', '2025-08-07 14:30:00', 'Returned'),
(2, 3, 9, '2025-08-05 11:00:00', '2025-08-12 00:00:00', '2025-08-11 11:00:00', 'Returned'),
(3, 5, 24, '2025-08-10 15:00:00', '2025-08-17 00:00:00', '2025-08-18 16:00:00', 'Returned'),
(4, 4, 2, '2025-08-15 16:00:00', '2025-08-22 00:00:00', NULL, 'Overdue'),
(5, 6, 19, '2025-08-20 09:00:00', '2025-08-27 00:00:00', NULL, 'Overdue'),
(6, 7, 6, '2025-08-28 17:00:00', '2025-09-04 00:00:00', NULL, 'On Loan'),
(7, 8, 12, '2025-09-01 10:00:00', '2025-09-08 00:00:00', NULL, 'On Loan'),
(8, 10, 27, '2025-09-01 11:00:00', '2025-09-08 00:00:00', NULL, 'On Loan');


INSERT INTO `Fines` (`FineID`, `LoanID`, `UserID`, `Amount`, `Reason`, `Status`) VALUES
(1, 4, 4, 4000.00, 'Keterlambatan pengembalian 4 hari', 'Paid'),
(2, 5, 6, 5000.00, 'Keterlambatan pengembalian 5 hari', 'Unpaid');


INSERT INTO `Reservations` (`ReservationID`, `BookID`, `UserID`, `RequestDate`, `Status`) VALUES
(1, 1, 4, '2025-08-20 10:00:00', 'Pending'),
(2, 3, 5, '2025-08-22 11:30:00', 'Pending'),
(3, 12, 2, '2025-08-24 09:00:00', 'Pending');