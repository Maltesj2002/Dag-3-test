# simulated-city-template

This is a template repository.

Get started by reading [docs/setup.md](docs/setup.md).
See [docs/overview.md](docs/overview.md) for an overview of the base module content.

## Template for a project
Use this section as your project build prompt.
Think about these four components and the messages they send between each other.

Before you write any code, use the coding agent in planning mode and focus on documentation first. Draft the docs that explain the feature, workflow, and configuration as part of the plan, then implement only after the docs are clear.

### My Smart City Project: [Project Name]
Working weather and walking people simulation

#### 1. The Trigger (Who/What is moving?)
Describe the **Agents** (Humans, Animals, Vehicles) and the **Surroundings** (Weather, Time).
Five randomized people with first and last names start around "Trianglen" in Copenhagen and walk around randomly. They are visualized on the map with five markers using five randomized colors.

The weather changes between sunny and raining. This changes the sky color from blue to black.

The weather changes every 10 seconds.

When it rains, each person moves to the nearest of five coffee shops. The coffee shops are marked in black. The coffee shop locations match real coffee shops around "Trianglen" in Copenhagen.

#### 2. The Observer (What does the city see?)
What **Sensor** picks up the information? 
*Example: An infrared sensor inside the bin detects the height of the trash.*
The five people are the sensors. When it rains they sense the weather and walk to the nearest coffee shop until the rain stops. When it is sunny they walk around randomly.

#### 3. The Control Center (The Logic)
How does the city "think" about this information?
*Example: If the trash height is more than 80%, send a signal to the garbage department.*
The weather controls person behavior: when it rains they go to the nearest coffee shop and wait, and when it is sunny they resume random walking.


#### 4. The Response (What happens next?)
What is the **Controller** that changes the city?
*Example: A digital map in the garbage truck updates to show a "High Priority" pickup.*
When it rains, the sky turns black and people go to the nearest coffee shop and wait out the rain. When sunny weather returns, the sky turns blue and people continue random walking.