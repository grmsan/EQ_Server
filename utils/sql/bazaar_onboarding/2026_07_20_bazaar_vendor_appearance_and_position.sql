-- Generated from live database state on 2026-07-20
CREATE TABLE IF NOT EXISTS `npc_types_backup_2026_07_20_bazaar_vendor_appearance` AS
SELECT * FROM `npc_types` WHERE `id` BETWEEN 990202 AND 990233;

CREATE TABLE IF NOT EXISTS `spawn2_backup_2026_07_20_bazaar_vendor_position` AS
SELECT * FROM `spawn2` WHERE `id` BETWEEN 3270202 AND 3270233;

UPDATE `npc_types` SET `race` = 1, `class` = 20, `gender` = 0, `texture` = 3, `helmtexture` = 0, `face` = 7, `size` = 6.0 WHERE `id` = 990202;
UPDATE `spawn2` SET `x` = 97.629963, `y` = -447.407105, `z` = 4.54, `heading` = 125.5 WHERE `id` = 3270202;
UPDATE `npc_types` SET `race` = 1, `class` = 20, `gender` = 0, `texture` = 3, `helmtexture` = 0, `face` = 3, `size` = 6.0 WHERE `id` = 990203;
UPDATE `spawn2` SET `x` = 97.323215, `y` = -437.411811, `z` = 4.54, `heading` = 125.5 WHERE `id` = 3270203;
UPDATE `npc_types` SET `race` = 1, `class` = 21, `gender` = 0, `texture` = 3, `helmtexture` = 0, `face` = 4, `size` = 6.0 WHERE `id` = 990204;
UPDATE `spawn2` SET `x` = -102.333385, `y` = -341.708628, `z` = 4.61, `heading` = 127.25 WHERE `id` = 3270204;
UPDATE `npc_types` SET `race` = 1, `class` = 21, `gender` = 0, `texture` = 2, `helmtexture` = 0, `face` = 1, `size` = 6.0 WHERE `id` = 990205;
UPDATE `spawn2` SET `x` = -102.425423, `y` = -331.709051, `z` = 4.61, `heading` = 127.25 WHERE `id` = 3270205;
UPDATE `npc_types` SET `race` = 1, `class` = 22, `gender` = 0, `texture` = 3, `helmtexture` = 0, `face` = 8, `size` = 6.0 WHERE `id` = 990206;
UPDATE `spawn2` SET `x` = -102.544592, `y` = -367.632924, `z` = 4.54, `heading` = 127.75 WHERE `id` = 3270206;
UPDATE `npc_types` SET `race` = 1, `class` = 22, `gender` = 0, `texture` = 3, `helmtexture` = 0, `face` = 0, `size` = 6.0 WHERE `id` = 990207;
UPDATE `spawn2` SET `x` = -102.575272, `y` = -357.632971, `z` = 4.54, `heading` = 127.75 WHERE `id` = 3270207;
UPDATE `npc_types` SET `race` = 1, `class` = 23, `gender` = 1, `texture` = 1, `helmtexture` = 0, `face` = 1, `size` = 6.0 WHERE `id` = 990208;
UPDATE `spawn2` SET `x` = -108.334404, `y` = -464.503163, `z` = 4.54, `heading` = 382.5 WHERE `id` = 3270208;
UPDATE `npc_types` SET `race` = 1, `class` = 23, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 7, `size` = 6.0 WHERE `id` = 990209;
UPDATE `spawn2` SET `x` = -108.150336, `y` = -474.501469, `z` = 4.54, `heading` = 382.5 WHERE `id` = 3270209;
UPDATE `npc_types` SET `race` = 1, `class` = 24, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 0, `size` = 6.0 WHERE `id` = 990210;
UPDATE `spawn2` SET `x` = 92.499056, `y` = -330.284187, `z` = 4.61, `heading` = 383.5 WHERE `id` = 3270210;
UPDATE `npc_types` SET `race` = 1, `class` = 24, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 6, `size` = 6.0 WHERE `id` = 990211;
UPDATE `spawn2` SET `x` = 92.560415, `y` = -340.283998, `z` = 4.61, `heading` = 383.5 WHERE `id` = 3270211;
UPDATE `npc_types` SET `race` = 1, `class` = 25, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 1, `size` = 6.0 WHERE `id` = 990212;
UPDATE `spawn2` SET `x` = -107.588345, `y` = -437.355846, `z` = 4.54, `heading` = 382.75 WHERE `id` = 3270212;
UPDATE `npc_types` SET `race` = 1, `class` = 25, `gender` = 1, `texture` = 1, `helmtexture` = 0, `face` = 2, `size` = 6.0 WHERE `id` = 990213;
UPDATE `spawn2` SET `x` = -107.434953, `y` = -447.35467, `z` = 4.54, `heading` = 382.75 WHERE `id` = 3270213;
UPDATE `npc_types` SET `race` = 1, `class` = 26, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 2, `size` = 6.0 WHERE `id` = 990214;
UPDATE `spawn2` SET `x` = 94.696614, `y` = -366.578653, `z` = 4.54, `heading` = 127.25 WHERE `id` = 3270214;
UPDATE `npc_types` SET `race` = 1, `class` = 26, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 5, `size` = 6.0 WHERE `id` = 990215;
UPDATE `spawn2` SET `x` = 94.604576, `y` = -356.579076, `z` = 4.54, `heading` = 127.25 WHERE `id` = 3270215;
UPDATE `npc_types` SET `race` = 1, `class` = 27, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 2, `size` = 6.0 WHERE `id` = 990216;
UPDATE `spawn2` SET `x` = -106.810596, `y` = -358.35051, `z` = 4.54, `heading` = 382.25 WHERE `id` = 3270216;
UPDATE `npc_types` SET `race` = 1, `class` = 27, `gender` = 1, `texture` = 0, `helmtexture` = 0, `face` = 5, `size` = 6.0 WHERE `id` = 990217;
UPDATE `spawn2` SET `x` = -106.595855, `y` = -368.348204, `z` = 4.54, `heading` = 382.25 WHERE `id` = 3270217;
UPDATE `npc_types` SET `race` = 1, `class` = 28, `gender` = 1, `texture` = 1, `helmtexture` = 0, `face` = 5, `size` = 6.0 WHERE `id` = 990218;
UPDATE `spawn2` SET `x` = 95.902408, `y` = -420.721413, `z` = 4.62, `heading` = 127.0 WHERE `id` = 3270218;
UPDATE `npc_types` SET `race` = 1, `class` = 28, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 1, `size` = 6.0 WHERE `id` = 990219;
UPDATE `spawn2` SET `x` = 95.779692, `y` = -410.722166, `z` = 4.62, `heading` = 127.0 WHERE `id` = 3270219;
UPDATE `npc_types` SET `race` = 2, `class` = 29, `gender` = 0, `texture` = 2, `helmtexture` = 0, `face` = 1, `size` = 7.0 WHERE `id` = 990220;
UPDATE `spawn2` SET `x` = 93.410413, `y` = -437.825987, `z` = 4.54, `heading` = 384.5 WHERE `id` = 3270220;
UPDATE `npc_types` SET `race` = 2, `class` = 29, `gender` = 0, `texture` = 2, `helmtexture` = 0, `face` = 2, `size` = 7.0 WHERE `id` = 990221;
UPDATE `spawn2` SET `x` = 93.349054, `y` = -447.825798, `z` = 4.54, `heading` = 384.5 WHERE `id` = 3270221;
UPDATE `npc_types` SET `race` = 1, `class` = 30, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 7, `size` = 6.0 WHERE `id` = 990222;
UPDATE `spawn2` SET `x` = 90.919998, `y` = -356.779999, `z` = 4.54, `heading` = 384.0 WHERE `id` = 3270222;
UPDATE `npc_types` SET `race` = 1, `class` = 30, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 1, `size` = 6.0 WHERE `id` = 990223;
UPDATE `spawn2` SET `x` = 90.919998, `y` = -366.779999, `z` = 4.54, `heading` = 384.0 WHERE `id` = 3270223;
UPDATE `npc_types` SET `race` = 1, `class` = 31, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 7, `size` = 6.0 WHERE `id` = 990224;
UPDATE `spawn2` SET `x` = -101.70414, `y` = -473.748198, `z` = 4.54, `heading` = 129.75 WHERE `id` = 3270224;
UPDATE `npc_types` SET `race` = 1, `class` = 31, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 2, `size` = 6.0 WHERE `id` = 990225;
UPDATE `spawn2` SET `x` = -101.489399, `y` = -463.750504, `z` = 4.54, `heading` = 129.75 WHERE `id` = 3270225;
UPDATE `npc_types` SET `race` = 1, `class` = 32, `gender` = 1, `texture` = 0, `helmtexture` = 0, `face` = 6, `size` = 6.0 WHERE `id` = 990226;
UPDATE `spawn2` SET `x` = -100.625595, `y` = -448.346843, `z` = 4.61, `heading` = 126.5 WHERE `id` = 3270226;
UPDATE `npc_types` SET `race` = 1, `class` = 32, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 5, `size` = 6.0 WHERE `id` = 990227;
UPDATE `spawn2` SET `x` = -100.809663, `y` = -438.348537, `z` = 4.61, `heading` = 126.5 WHERE `id` = 3270227;
UPDATE `npc_types` SET `race` = 1, `class` = 33, `gender` = 0, `texture` = 12, `helmtexture` = 0, `face` = 4, `size` = 6.0 WHERE `id` = 990228;
UPDATE `spawn2` SET `x` = -107.165855, `y` = -385.371797, `z` = 4.54, `heading` = 385.75 WHERE `id` = 3270228;
UPDATE `npc_types` SET `race` = 1, `class` = 33, `gender` = 0, `texture` = 0, `helmtexture` = 0, `face` = 6, `size` = 6.0 WHERE `id` = 990229;
UPDATE `spawn2` SET `x` = -107.380596, `y` = -395.369491, `z` = 4.54, `heading` = 385.75 WHERE `id` = 3270229;
UPDATE `npc_types` SET `race` = 2, `class` = 34, `gender` = 0, `texture` = 1, `helmtexture` = 0, `face` = 6, `size` = 7.0 WHERE `id` = 990230;
UPDATE `spawn2` SET `x` = 91.907589, `y` = -409.528587, `z` = 4.54, `heading` = 383.0 WHERE `id` = 3270230;
UPDATE `npc_types` SET `race` = 9, `class` = 34, `gender` = 0, `texture` = 17, `helmtexture` = 0, `face` = 0, `size` = 8.0 WHERE `id` = 990231;
UPDATE `spawn2` SET `x` = 92.030305, `y` = -419.527834, `z` = 4.54, `heading` = 383.0 WHERE `id` = 3270231;
UPDATE `npc_types` SET `race` = 2, `class` = 35, `gender` = 1, `texture` = 2, `helmtexture` = 0, `face` = 3, `size` = 7.0 WHERE `id` = 990232;
UPDATE `spawn2` SET `x` = 96.236924, `y` = -474.512084, `z` = 4.54, `heading` = 126.0 WHERE `id` = 3270232;
UPDATE `npc_types` SET `race` = 10, `class` = 35, `gender` = 0, `texture` = 2, `helmtexture` = 0, `face` = 3, `size` = 9.0 WHERE `id` = 990233;
UPDATE `spawn2` SET `x` = 95.991511, `y` = -464.515096, `z` = 4.54, `heading` = 126.0 WHERE `id` = 3270233;

-- Appearance and placement summary
-- Warrior Levels 1-30: appearance npc 1063, x=97.630, y=-447.407, heading=125.50
-- Warrior Levels 31-50: appearance npc 1064, x=97.323, y=-437.412, heading=125.50
-- Cleric Levels 1-30: appearance npc 1046, x=-102.333, y=-341.709, heading=127.25
-- Cleric Levels 31-50: appearance npc 1067, x=-102.425, y=-331.709, heading=127.25
-- Paladin Levels 1-30: appearance npc 1007, x=-102.545, y=-367.633, heading=127.75
-- Paladin Levels 31-50: appearance npc 1043, x=-102.575, y=-357.633, heading=127.75
-- Ranger Levels 1-30: appearance npc 3023, x=-108.334, y=-464.503, heading=382.50
-- Ranger Levels 31-50: appearance npc 3024, x=-108.150, y=-474.501, heading=382.50
-- Shadow Knight Levels 1-30: appearance npc 10099, x=92.499, y=-330.284, heading=383.50
-- Shadow Knight Levels 31-50: appearance npc 10100, x=92.560, y=-340.284, heading=383.50
-- Druid Levels 1-30: appearance npc 3034, x=-107.588, y=-437.356, heading=382.75
-- Druid Levels 31-50: appearance npc 3035, x=-107.435, y=-447.355, heading=382.75
-- Monk Levels 1-30: appearance npc 2075, x=94.697, y=-366.579, heading=127.25
-- Monk Levels 31-50: appearance npc 2077, x=94.605, y=-356.579, heading=127.25
-- Bard Levels 1-30: appearance npc 1049, x=-106.811, y=-358.351, heading=382.25
-- Bard Levels 31-50: appearance npc 1050, x=-106.596, y=-368.348, heading=382.25
-- Rogue Levels 1-30: appearance npc 2033, x=95.902, y=-420.721, heading=127.00
-- Rogue Levels 31-50: appearance npc 2056, x=95.780, y=-410.722, heading=127.00
-- Shaman Levels 1-30: appearance npc 29023, x=93.410, y=-437.826, heading=384.50
-- Shaman Levels 31-50: appearance npc 29058, x=93.349, y=-447.826, heading=384.50
-- Necromancer Levels 1-30: appearance npc 10091, x=90.920, y=-356.780, heading=384.00
-- Necromancer Levels 31-50: appearance npc 10092, x=90.920, y=-366.780, heading=384.00
-- Wizard Levels 1-30: appearance npc 1053, x=-101.704, y=-473.748, heading=129.75
-- Wizard Levels 31-50: appearance npc 1054, x=-101.489, y=-463.751, heading=129.75
-- Magician Levels 1-30: appearance npc 1060, x=-100.626, y=-448.347, heading=126.50
-- Magician Levels 31-50: appearance npc 1061, x=-100.810, y=-438.349, heading=126.50
-- Enchanter Levels 1-30: appearance npc 1028, x=-107.166, y=-385.372, heading=385.75
-- Enchanter Levels 31-50: appearance npc 1056, x=-107.381, y=-395.369, heading=385.75
-- Beastlord Levels 1-30: appearance npc 29016, x=91.908, y=-409.529, heading=383.00
-- Beastlord Levels 31-50: appearance npc 40025, x=92.030, y=-419.528, heading=383.00
-- Berserker Levels 1-30: appearance npc 29090, x=96.237, y=-474.512, heading=126.00
-- Berserker Levels 31-50: appearance npc 49083, x=95.992, y=-464.515, heading=126.00
