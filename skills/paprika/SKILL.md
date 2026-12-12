---
name: paprika
description: >-
  Query the local Paprika Recipe Manager library on macOS. Use for recipe searches and exports, ingredients, categories, meal plans, menus, grocery lists, or pantry contents.
---

# Paprika

Use `scripts/paprika-sql` to query Paprika's local Core Data SQLite database without a login or network. The script opens the database read-only, adds views, and sees edits as soon as Paprika saves them.

Never write to the database, even through another tool. Core Data caches rows while Paprika runs, and direct writes do not sync to other devices.

## Run a query

```bash
scripts/paprika-sql -json "select name, rating, categories from recipes where rating = 5"
```

- Pass any `sqlite3` flags before the SQL: `-json` for data you will process, `-header -box` for a table to show the user, `-markdown` for notes.
- `scripts/paprika-sql --path` prints the data folder. Set `PAPRIKA_DATA` to point at a different one.
- Exit code 2 means a Paprika update changed the schema. The message names the missing table or column. Fix the view in `scripts/paprika-sql` and rerun before answering.

## Views

| View | Columns |
| --- | --- |
| `recipes` | `uid`, `name`, `rating` (0 to 5), `favorite`, `pinned`, `categories` (comma-separated), `servings`, `prep_time`, `cook_time`, `total_time`, `difficulty`, `source`, `source_url`, `description`, `ingredients`, `directions`, `notes`, `nutrition`, `photo_path`, `image_url`, `created` |
| `ingredients` | `recipe_uid`, `recipe`, `n` (line number), `line` |
| `categories` | `name`, `parent`, `recipe_count` |
| `meals` | `date`, `meal_type`, `name`, `recipe_uid`, `scale` |
| `menus` | `menu`, `notes`, `day`, `meal_type`, `name`, `recipe_uid`, `scale` |
| `groceries` | `list`, `aisle`, `name`, `ingredient`, `quantity`, `recipe`, `purchased` |
| `pantry` | `ingredient`, `quantity`, `aisle`, `location`, `in_stock`, `notes`, `expires`, `purchased` |

The views exclude trashed recipes. Dates and times are local.

Paprika stores `ingredients`, `directions`, and `notes` as entered or imported, one item per line. Match ingredients with `LIKE` and inspect the results: a search for "pepper" also matches "bell pepper".

`photo_path` is the full path to the recipe's photo on disk, so you can open or attach it. The raw Core Data tables (`ZRECIPE`, `ZMEAL`, and so on) are still there if a view lacks a column.

## Common queries

Find by name, ingredient, or category:

```sql
select name, rating, total_time from recipes where name like '%pasta%';
select distinct recipe from ingredients where line like '%leek%';
select name from recipes where categories like '%Fall Recipes%';
```

Show one recipe in full: select every column from `recipes` for its `uid` or exact `name`.

Recipes that use all of several ingredients:

```sql
select recipe from ingredients group by recipe_uid
having sum(line like '%leek%') > 0 and sum(line like '%potato%') > 0;
```

The meal plan for a week, and the open grocery list by aisle:

```sql
select date, meal_type, name from meals where date between '2026-11-23' and '2026-11-29' order by date;
select aisle, name, recipe from groceries where purchased = 0 order by aisle;
```

## Export

To export recipes, query `recipes` with `-json` and write one file per recipe where the user asks. Never write exports into the Paprika folder.

For Markdown, start with the recipe name, then list the source, servings, and times. Use bullets for ingredients and numbered steps for directions.
