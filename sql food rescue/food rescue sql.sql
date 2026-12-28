CREATE DATABASE  IF NOT EXISTS `foodrescue` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
USE `foodrescue`;
-- MySQL dump 10.13  Distrib 8.0.46, for Win64 (x86_64)
--
-- Host: localhost    Database: foodrescue
-- ------------------------------------------------------
-- Server version	8.0.46

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `donation_requests`
--

DROP TABLE IF EXISTS `donation_requests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `donation_requests` (
  `request_id` int NOT NULL AUTO_INCREMENT,
  `donation_id` int NOT NULL,
  `charity_id` int NOT NULL,
  `requested_quantity` int NOT NULL,
  `request_status` varchar(30) NOT NULL DEFAULT 'pending',
  `request_date` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `collected_at` datetime DEFAULT NULL,
  PRIMARY KEY (`request_id`),
  KEY `donation_id` (`donation_id`),
  KEY `charity_id` (`charity_id`),
  CONSTRAINT `donation_requests_ibfk_1` FOREIGN KEY (`donation_id`) REFERENCES `food_donations` (`donation_id`),
  CONSTRAINT `donation_requests_ibfk_2` FOREIGN KEY (`charity_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donation_requests`
--

LOCK TABLES `donation_requests` WRITE;
/*!40000 ALTER TABLE `donation_requests` DISABLE KEYS */;
INSERT INTO `donation_requests` VALUES (1,2,2,1,'collected','2026-12-22 19:49:24','2026-12-23 14:21:59'),(2,3,12,2,'approved','2026-12-22 21:59:00',NULL),(3,2,12,1,'rejected','2026-12-22 21:59:23',NULL),(4,2,12,1,'collected','2026-12-23 07:12:19','2026-12-23 12:34:37'),(5,5,12,5,'collected','2026-12-23 09:20:44','2026-12-23 14:21:55'),(6,5,12,1,'collected','2026-12-23 09:26:03','2026-12-23 16:14:19');
/*!40000 ALTER TABLE `donation_requests` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `food_donations`
--

DROP TABLE IF EXISTS `food_donations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `food_donations` (
  `donation_id` int NOT NULL AUTO_INCREMENT,
  `donor_id` int NOT NULL,
  `food_name` varchar(100) NOT NULL,
  `category` varchar(50) DEFAULT NULL,
  `quantity` int NOT NULL,
  `description` text,
  `pickup_location` varchar(255) DEFAULT NULL,
  `pickup_deadline` datetime DEFAULT NULL,
  `storage_details` text,
  `status` varchar(30) DEFAULT 'available',
  PRIMARY KEY (`donation_id`),
  KEY `donor_id` (`donor_id`),
  CONSTRAINT `food_donations_ibfk_1` FOREIGN KEY (`donor_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `food_donations`
--

LOCK TABLES `food_donations` WRITE;
/*!40000 ALTER TABLE `food_donations` DISABLE KEYS */;
INSERT INTO `food_donations` VALUES (1,1,'fresh bread loaves','Bakery',20,'','Sector F-7, Islamabad','2026-12-23 00:28:00','keep refrigereted','available'),(2,1,'fresh bread loaves','Bakery',18,'','Sector F-7, Islamabad','2026-12-24 18:00:00','keep refrigereted','available'),(3,11,'fresh bread loaves','Bakery',18,'','Sector F-7, Islamabad','2026-12-24 18:00:00','keep refrigereted','available'),(4,1,'fresh bread loaves','Bakery',12,'','Sector F-7, Islamabad','2026-12-18 12:08:00','keep refrigereted','available'),(5,1,'Vegetable Rice','Cooked Meals',4,'Freshly prepared vegetable rice','Islamabad','2026-12-26 17:17:00','Stored under appropriate food-safe conditions','available'),(6,1,'Alfredo Pasta','Cooked Meals',100,'very tasty food','Sector F-7, Islamabad','2026-12-28 11:41:00','keep refrigereted','available');
/*!40000 ALTER TABLE `food_donations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `notifications`
--

DROP TABLE IF EXISTS `notifications`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notifications` (
  `notification_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `message` varchar(255) NOT NULL,
  `is_read` tinyint(1) DEFAULT '0',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`notification_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `notifications_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=10 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `notifications`
--

LOCK TABLES `notifications` WRITE;
/*!40000 ALTER TABLE `notifications` DISABLE KEYS */;
INSERT INTO `notifications` VALUES (1,12,'Your request #2 for donation #3 has been approved.',0,'2026-12-22 22:02:02'),(2,12,'Your request #3 for donation #2 has been rejected.',0,'2026-12-22 22:02:33'),(3,12,'Your request #4 for donation #2 has been approved.',0,'2026-12-23 07:12:56'),(4,12,'Pickup confirmed as collected for: fresh bread loaves (request #4).',0,'2026-12-23 07:34:37'),(5,12,'Your request #5 for donation #5 has been approved.',0,'2026-12-23 09:21:52'),(6,12,'Pickup confirmed as collected for: Vegetable Rice (request #5).',0,'2026-12-23 09:21:55'),(7,2,'Pickup confirmed as collected for: fresh bread loaves (request #1).',0,'2026-12-23 09:21:59'),(8,12,'Your request #6 for donation #5 has been approved.',0,'2026-12-23 09:26:33'),(9,12,'Pickup confirmed as collected for: Vegetable Rice (request #6).',0,'2026-12-23 11:14:19');
/*!40000 ALTER TABLE `notifications` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `organizations`
--

DROP TABLE IF EXISTS `organizations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `organizations` (
  `organization_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `organization_name` varchar(150) DEFAULT NULL,
  `address` varchar(255) DEFAULT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `verification_status` varchar(20) DEFAULT 'pending',
  `is_verified` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`organization_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `organizations_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `organizations`
--

LOCK TABLES `organizations` WRITE;
/*!40000 ALTER TABLE `organizations` DISABLE KEYS */;
INSERT INTO `organizations` VALUES (1,1,'Hope Pantry','Main Street','03001234567','verified',1),(2,1,'Test Reject Pantry','Second Street','03007654321','verified',1);
/*!40000 ALTER TABLE `organizations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `users`
--

DROP TABLE IF EXISTS `users`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `users` (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('donor','charity','admin') NOT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=23 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `users`
--

LOCK TABLES `users` WRITE;
/*!40000 ALTER TABLE `users` DISABLE KEYS */;
INSERT INTO `users` VALUES (1,'Ali khan','ali@test.com','scrypt:32768:8:1$P0HqFHO7ASiA8SOL$7bc8531853e252aea5b47bb26bbf8b4e2f14f9fb08add06fa0a6cb17888d4ccc5302e4ad55d952330b419dcdcdbf6797c619c754a1f769335c1e10cb541cf028','donor','2026-12-22 19:07:04'),(2,'sara','sara@12','scrypt:32768:8:1$b7E1Jk5mqWAwXdwN$e91e68d5d6346b12470f8931ffc3fd4b7a317ef5950a36b53169e744bd9cca12def2dfb03b8a5e79fa82de2ad4a9371ddb1bfd5d2002eaaef97159c9287978dd','charity','2026-12-22 19:37:02'),(3,'admin','admin@test.com','scrypt:32768:8:1$75jUaTXtrZA5Wl1I$62eb7b3edd5e0798b45683ef1ce55d3306eea4d12d77634f1b675886ab5b93a56474b7a6822ddd9abdd15d777c667725d477ba14d70654642998b2673e90bc5e','admin','2026-12-22 20:17:24'),(6,'admin','admin@45test.com','scrypt:32768:8:1$HaotbFIDBgguwKyq$82fb55363ffae622e91a49c4a6d2028a2b131ecc3684b0f51430a1ee6f8c7e67aea227c967b7e83ff0e6163c3be98f25425552f4d90035e423be741ce24cfe3c','donor','2026-12-22 20:21:36'),(8,'zara khan','zara@12khan','scrypt:32768:8:1$L9vpcz4Ldyg0Vpvl$ebb4628709e54f4addb9941a72999d05c98ba84f8ac39ed13abea732b2f6dda963b5b4e67f8f98182f1f5946887426f951c4987ddb754aa3562ddd032a44d52a','donor','2026-12-22 20:32:26'),(9,'kinza','kinza@12.com','scrypt:32768:8:1$HBx8ViFIho0JvWxK$91488740453c41b019fbfe6a8e7940f149a653de2ed0e669313a7c13f7b9b52a06d4ebaa5f3951d08cbb4ec41a9e14b1004b0999e727f32f619c49364dc82c80','donor','2026-12-22 20:33:54'),(11,'saba khan','saba@1234.com','scrypt:32768:8:1$qFvTNMJcHHLWwF9V$21c2f06604a76cccc8471d3007ec3633a609430cf337fa27ea4fcdf33d41812f7ee929b21a5dccb0e565a184402a2ec5fa5d58e2f32323070f19ca6d8bfce02e','donor','2026-12-22 20:35:17'),(12,'asad','asad@123.com','scrypt:32768:8:1$ej2Wgbajj9ODwtP4$19ca48cb8a4fd17042d5778479e970fff112274c8dab90eb3ff7ddd75ef33b5334f3c1d0172d81d63a5a8b2396a51f4cf26b861d07fc0a9c2514ce37aaa543db','charity','2026-12-22 21:58:04'),(14,'Mohsin Admin','moshin@44.com','scrypt:32768:8:1$ya6iwPbJIR29DRYI$f7388378fe7529f8adfe3508abda0044ce0492589cda3164e650292a27a2c72c55bf6dd836a22bb20cbd404162eb5d344d39c0072bddf9e36c0a2b15f0d7c916','admin','2026-12-23 08:21:57'),(15,'fizza','fizza@123.com','scrypt:32768:8:1$8ZFkflmyzdU8paFH$d64609e10495763daffd0d9c0223edd673e1db74bf78b9e562d4559d34c00c9f4027381b60d49eb123eae1080f16a456fdd268f668898217edaf2e0b850f9bc0','donor','2026-12-23 09:11:24'),(17,'Tehseen Malik','tehseen141@gmail.com','scrypt:32768:8:1$GUfW1GJA5qEsqzdQ$5aecaf320da8ffdead6b20b3d58bf3b50b37ad0a34f88af3e965b731308941ebd83760a0913be9b098bfa13f21c4af7b049bdac0367b269f89a67a46e7867596','donor','2026-12-28 06:40:48'),(19,'Ali Tareen','ali2@test.com','scrypt:32768:8:1$pd9SvyB1sO41JJya$d803cc1910da660007bb471f0788db25bec41a28bc4b43aa9858da08206667a46f449abc5114b64527c532b0f5ab1e0108bbe9e0bd45cb57ff028fff6510c5a0','donor','2026-12-28 06:43:07'),(20,'Ali Zaidi','ali45@test.com','scrypt:32768:8:1$SIfj50HXB3e3o0GP$c57ee988da9b09542c7aa2490d2671e3b2ed73466c9865e3755c6b269f2daada4d4288112cc0177bc6f61d34900484b90caa5e4e359b4dbee8364bfbcba2d17f','charity','2026-12-28 06:43:26');
/*!40000 ALTER TABLE `users` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-28 23:49:20
