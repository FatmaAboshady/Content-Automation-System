from openai import OpenAI
import os

client = OpenAI()

def create_image(image_idea, size):
    image = client.images.generate(
        model = "dall-e-3",
        prompt = image_idea,
        n = 1,
        size = size
    )
    print(image)
    return image