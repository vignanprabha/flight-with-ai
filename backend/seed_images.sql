USE flight_ai_game;

INSERT INTO images (id, level, file_path, original_prompt, active)
VALUES
  (UUID(), 'easy', 'images/easy/easy1.png', 'A photograph of a human hand and a robotic hand about to shake, symbolizing AI and human collaboration.', 1),
  (UUID(), 'easy', 'images/easy/easy2.png', 'A friendly, cartoonish robot enthusiastically waving hello, set against a simple white background, bright and cheerful.', 1),
  (UUID(), 'easy', 'images/easy/easy3.png', 'An oil painting of an AI algorithm trying to understand human emotion by studying a collection of antique masks, each showing a different expression (joy, anger, sadness).', 1),
  (UUID(), 'medium', 'images/medium/medium3.png', 'A glowing, translucent brain made of data and numbers, floating inside a vast, dark server room filled with racks of computers.', 1),
  (UUID(), 'hard', 'images/hard/hard2.png', 'An oil painting of an AI algorithm trying to understand human emotion by studying a collection of antique masks, each showing a different expression (joy, anger, sadness).', 1),
  (UUID(), 'hard', 'images/hard/hard3.png', 'A surreal, dream-like landscape where trees are made of circuit boards and the river is a flowing stream of binary code (0s and 1s). In the sky, the clouds are shaped like neural network diagrams.', 1),
  (UUID(), 'medium', 'images/medium/medium1.png', 'A digital art painting of a sad robot sitting on a park bench in the rain, looking at a single glowing flower.', 1),
  (UUID(), 'medium', 'images/medium/medium2.png', 'An old, wise android with a weathered face, wearing monks robes, meditating in a futuristic Japanese temple. Cherry blossoms are floating in the air. 4K, photorealistic', 1),
  (UUID(), 'hard', 'images/hard/hard1.png', 'The concept of AI loneliness represented as a single, glowing data cube isolated in the center of a vast, empty, brutalist concrete hall. A single beam of light shines on the cube. Melancholy and minimalist.', 1);
