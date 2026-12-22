-- Curated appearance pass for Bazaar class vendors.
-- This replaces the weak "copy arbitrary guildmaster rows" approach with
-- class-themed visuals sourced primarily from the active Bazaar guildmasters,
-- plus a few hand-picked alternates for variety and stronger weapon display.

CREATE TABLE IF NOT EXISTS `npc_types_backup_2026_07_20_bazaar_vendor_curated_appearance` AS
SELECT * FROM `npc_types` WHERE `id` BETWEEN 990202 AND 990233;

-- Warrior
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 2, `class` = 20, `gender` = 0, `texture` = 3, `helmtexture` = 0,
    `size` = 7.0, `face` = 2, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 146, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990202;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 20, `gender` = 1, `texture` = 3, `helmtexture` = 0,
    `size` = 6.0, `face` = 5, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 10653, `d_melee_texture2` = 10653, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990203;

-- Cleric
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 21, `gender` = 0, `texture` = 3, `helmtexture` = 0,
    `size` = 6.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 156, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990204;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 8, `class` = 21, `gender` = 1, `texture` = 3, `helmtexture` = 0,
    `size` = 4.0, `face` = 2, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 156, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990205;

-- Paladin
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 22, `gender` = 0, `texture` = 3, `helmtexture` = 0,
    `size` = 6.0, `face` = 8, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 160, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990206;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 3, `class` = 22, `gender` = 0, `texture` = 3, `helmtexture` = 0,
    `size` = 6.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 160, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990207;

-- Ranger
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 23, `gender` = 0, `texture` = 2, `helmtexture` = 0,
    `size` = 6.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 149, `d_melee_texture2` = 149, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990208;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 4, `class` = 23, `gender` = 1, `texture` = 1, `helmtexture` = 0,
    `size` = 5.0, `face` = 1, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 149, `d_melee_texture2` = 149, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990209;

-- Shadow Knight
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 24, `gender` = 0, `texture` = 3, `helmtexture` = 0,
    `size` = 6.0, `face` = 7, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 145, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990210;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 6, `class` = 24, `gender` = 0, `texture` = 3, `helmtexture` = 0,
    `size` = 5.0, `face` = 6, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 203, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990211;

-- Druid
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 25, `gender` = 0, `texture` = 1, `helmtexture` = 0,
    `size` = 6.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 150, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990212;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 4, `class` = 25, `gender` = 1, `texture` = 1, `helmtexture` = 0,
    `size` = 5.0, `face` = 3, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 150, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990213;

-- Monk
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 128, `class` = 26, `gender` = 0, `texture` = 2, `helmtexture` = 2,
    `size` = 6.0, `face` = 6, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 159, `d_melee_texture2` = 159, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 2, `bracertexture` = 2, `handtexture` = 2,
    `legtexture` = 2, `feettexture` = 2
WHERE `id` = 990214;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 130, `class` = 26, `gender` = 0, `texture` = 2, `helmtexture` = 2,
    `size` = 5.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 159, `d_melee_texture2` = 159, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 2, `bracertexture` = 2, `handtexture` = 2,
    `legtexture` = 2, `feettexture` = 2
WHERE `id` = 990215;

-- Bard
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 27, `gender` = 0, `texture` = 1, `helmtexture` = 0,
    `size` = 6.0, `face` = 2, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 148, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990216;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 4, `class` = 27, `gender` = 1, `texture` = 1, `helmtexture` = 0,
    `size` = 5.0, `face` = 5, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 148, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990217;

-- Rogue
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 4, `class` = 28, `gender` = 0, `texture` = 1, `helmtexture` = 0,
    `size` = 5.0, `face` = 3, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 140, `d_melee_texture2` = 140, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990218;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 28, `gender` = 1, `texture` = 1, `helmtexture` = 0,
    `size` = 6.0, `face` = 5, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 140, `d_melee_texture2` = 140, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990219;

-- Shaman
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 2, `class` = 29, `gender` = 1, `texture` = 2, `helmtexture` = 0,
    `size` = 7.0, `face` = 6, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 154, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990220;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 2, `class` = 29, `gender` = 0, `texture` = 2, `helmtexture` = 0,
    `size` = 7.0, `face` = 2, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 154, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990221;

-- Necromancer
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 12, `class` = 30, `gender` = 1, `texture` = 6, `helmtexture` = 6,
    `size` = 3.0, `face` = 3, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 153, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 6, `bracertexture` = 6, `handtexture` = 6,
    `legtexture` = 6, `feettexture` = 6
WHERE `id` = 990222;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 30, `gender` = 0, `texture` = 6, `helmtexture` = 6,
    `size` = 6.0, `face` = 2, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 153, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 6, `bracertexture` = 6, `handtexture` = 6,
    `legtexture` = 6, `feettexture` = 6
WHERE `id` = 990223;

-- Wizard
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 31, `gender` = 0, `texture` = 16, `helmtexture` = 0,
    `size` = 6.0, `face` = 7, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 155, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990224;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 6, `class` = 31, `gender` = 1, `texture` = 15, `helmtexture` = 0,
    `size` = 5.0, `face` = 2, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 10766, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990225;

-- Magician
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 12, `class` = 32, `gender` = 0, `texture` = 16, `helmtexture` = 0,
    `size` = 5.0, `face` = 0, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 151, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990226;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 3, `class` = 32, `gender` = 1, `texture` = 14, `helmtexture` = 0,
    `size` = 6.0, `face` = 3, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 151, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990227;

-- Enchanter
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 5, `class` = 33, `gender` = 0, `texture` = 16, `helmtexture` = 0,
    `size` = 6.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 157, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990228;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 12, `class` = 33, `gender` = 1, `texture` = 16, `helmtexture` = 0,
    `size` = 3.0, `face` = 3, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 157, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 0, `bracertexture` = 0, `handtexture` = 0,
    `legtexture` = 0, `feettexture` = 0
WHERE `id` = 990229;

-- Beastlord
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 130, `class` = 34, `gender` = 0, `texture` = 13, `helmtexture` = 13,
    `size` = 5.0, `face` = 5, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 10029, `d_melee_texture2` = 10015, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 13, `bracertexture` = 13, `handtexture` = 13,
    `legtexture` = 13, `feettexture` = 13
WHERE `id` = 990230;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 34, `gender` = 1, `texture` = 13, `helmtexture` = 13,
    `size` = 6.0, `face` = 1, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 10029, `d_melee_texture2` = 10015, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 13, `bracertexture` = 13, `handtexture` = 13,
    `legtexture` = 13, `feettexture` = 13
WHERE `id` = 990231;

-- Berserker
UPDATE `npc_types`
SET `bodytype` = 1, `race` = 8, `class` = 35, `gender` = 0, `texture` = 19, `helmtexture` = 19,
    `size` = 4.0, `face` = 1, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 10727, `d_melee_texture2` = 0, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 19, `bracertexture` = 19, `handtexture` = 19,
    `legtexture` = 19, `feettexture` = 19
WHERE `id` = 990232;

UPDATE `npc_types`
SET `bodytype` = 1, `race` = 1, `class` = 35, `gender` = 0, `texture` = 3, `helmtexture` = 3,
    `size` = 6.0, `face` = 4, `armortint_id` = 0, `armortint_red` = 0, `armortint_green` = 0,
    `armortint_blue` = 0, `d_melee_texture1` = 10100, `d_melee_texture2` = 10668, `prim_melee_type` = 28,
    `sec_melee_type` = 28, `armtexture` = 3, `bracertexture` = 3, `handtexture` = 3,
    `legtexture` = 3, `feettexture` = 3
WHERE `id` = 990233;
