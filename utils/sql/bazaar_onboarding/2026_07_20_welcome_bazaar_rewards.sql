CREATE TABLE IF NOT EXISTS `tasks_backup_2026_07_20_welcome600100` AS
SELECT *
FROM `tasks`
WHERE `id` = 600100;

CREATE TABLE IF NOT EXISTS `items_backup_2026_07_20_bazaar_intro_pack` AS
SELECT *
FROM `items`
WHERE `id` IN (874402, 990320);

DROP TEMPORARY TABLE IF EXISTS `tmp_bazaar_intro_pack`;

CREATE TEMPORARY TABLE `tmp_bazaar_intro_pack` AS
SELECT *
FROM `items`
WHERE `id` = 874402;

UPDATE `tmp_bazaar_intro_pack`
SET
	`id` = 990320,
	`Name` = 'Bazaar Initiate Pack',
	`lore` = 'A sturdy pack issued to new arrivals of the Bazaar.',
	`bagslots` = 20,
	`nodrop` = 1,
	`norent` = 0,
	`price` = 0,
	`comment` = 'Created 2026-07-20 for Bazaar onboarding task 600100';

DELETE FROM `items`
WHERE `id` = 990320;

INSERT INTO `items`
SELECT *
FROM `tmp_bazaar_intro_pack`;

DROP TEMPORARY TABLE IF EXISTS `tmp_bazaar_intro_pack`;

UPDATE `tasks`
SET
	`cash_reward` = 10000,
	`reward_text` = '20-slot pack, 10 plat, starter gear'
WHERE `id` = 600100;
