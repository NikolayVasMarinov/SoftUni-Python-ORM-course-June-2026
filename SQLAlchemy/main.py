from models import engine, Recipe, Chef
from sqlalchemy import select
from sqlalchemy.orm import Session

session = Session(engine)

def create_recipe(name: str, ingredients: str, instructions: str) -> Recipe:
    with session:
        recipe = Recipe(name=name, ingredients=ingredients, instructions=instructions)
        session.add(recipe)
        session.commit()
        return recipe

def update_recipe_by_name(name: str, new_name: str, new_ingredients: str, new_instructions: str) -> None:
    with session:
        recipe = session.query(Recipe).filter(Recipe.name == name).first()
        recipe.name = new_name
        recipe.ingredients = new_ingredients
        recipe.instructions = new_instructions
        session.commit()

def delete_recipe_by_name(name: str) -> None:
    with session:
        recipe = session.query(Recipe).filter(Recipe.name == name).first()
        session.delete(recipe)
        session.commit()

def get_recipes_by_ingredient(ingredients: str) -> list[Recipe]:
    with session:
        stmt = select(Recipe).where(Recipe.ingredients.contains(ingredients))
        return list(session.scalars(stmt).all())

def swap_recipe_ingredients_by_name(first_recipe_name: str, second_recipe_name: str) -> None:
    with session.begin():
        first_recipe: Recipe | None = session.scalar(
            select(Recipe).where(Recipe.name == first_recipe_name)
        )
        second_recipe= session.scalar(
            select(Recipe).where(Recipe.name == second_recipe_name)
        )

        first_recipe.ingredients, second_recipe.ingredients = second_recipe.ingredients, first_recipe.ingredients

def relate_recipe_with_chef_by_name(recipe_name: str, chef_name: str) -> str:
    with session.begin():
        recipe: Recipe | None = session.scalar(select(Recipe).where(Recipe.name == recipe_name))
        chef: Chef | None = session.scalar(select(Chef).where(Chef.name == chef_name))

        if recipe.chef is not None:
            raise Exception(f"Recipe: {recipe_name} already has a related chef")

        if recipe is None:
            raise ValueError(f"Recipe '{recipe_name}' not found")

        if chef is None:
            raise ValueError(f"Chef '{chef_name}' not found")

        recipe.chef = chef

        return f"Related recipe {recipe_name} with chef {chef_name}"

def get_recipes_with_chef() -> str:
    with session:
        chefs = session.scalars(select(Chef)).all()

        result = []

        for chef in chefs:
            for recipe in chef.recipes:
                result.append(f"Recipe: {recipe.name} made by chef: {chef.name}")

        return "\n".join(result)
