from articles.feeding_helper_functions import process_paragraph, save_dita_topic

LANGUAGE = 'en'

if __name__ == "__main__":

  TEXT = """The meditative music, although quietly played in the background, can help drown out all the other \
      distractions within the home, allowing you to gain a tranquil and peaceful state while meditating—similar \
      to the sound of the water fountain."""

  TEXT = """This means that you should not try setting up a meditation room in an office. There is too much going \
      on in the space with a desk, papers, filing cabinets – not to mention the stressful thoughts that come \
      with what’s in an office – work, bills, etc."""

  TEXT = """You want to pick a room in your home that makes you feel good. This means a room that, when \
      you walk into it, makes you smile. In addition, you want it to be a quiet room in the house, and \
      definitely a room with a limited amount of traffic."""

  data = save_dita_topic(content=TEXT, url='test')
