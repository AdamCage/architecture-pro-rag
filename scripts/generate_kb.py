"""
Генерация базы знаний для RAG-бота.

Скрипт создаёт 33 документа на основе вселенной Star Wars,
заменяя все ключевые термины на вымышленные из terms_map.json.
Итоговые документы не могут быть распознаны как относящиеся к Star Wars.

Использование:
    uv run scripts/generate_kb.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "knowledge_base"
TERMS_FILE = ROOT / "terms_map.json"

# ─────────────────────────────────────────────────────────────
# Исходные тексты о вселенной Star Wars (будут трансформированы)
# ─────────────────────────────────────────────────────────────

DOCUMENTS: dict[str, str] = {
    # ── Персонажи (15) ──────────────────────────────────────
    "luke_skywalker": """# Luke Skywalker

Luke Skywalker was a legendary Jedi Knight and one of the greatest heroes of the Rebel Alliance. Born on the desert planet Tatooine, he was raised by his uncle Owen Lars and aunt Beru Lars on a moisture farm. Luke was the son of Anakin Skywalker and Padmé Amidala, though he did not learn this until much later in his life.

Luke's journey began when he discovered a hologram message hidden inside the droid R2-D2, a plea from Princess Leia Organa for help from Obi-Wan Kenobi. This led him to leave Tatooine and join the Rebel Alliance. Under the guidance of Obi-Wan Kenobi, Luke began training in the ways of the Force.

Luke played a pivotal role in the Battle of Yavin, where he destroyed the Death Star by firing proton torpedoes into a small thermal exhaust port, guided by the Force. This victory made him a hero of the Rebellion.

Later, Luke traveled to Dagobah to train with Jedi Master Yoda, where he deepened his connection to the Force. He learned the truth about his father, Darth Vader, during a confrontation on Cloud City on Bespin.

In the final confrontation during the Battle of Endor, Luke chose to surrender to Darth Vader, believing there was still good in him. His faith was rewarded when Vader turned against Emperor Palpatine to save his son, fulfilling the prophecy of the Chosen One. Luke went on to establish a new Jedi training academy to rebuild the Jedi Order.""",

    "darth_vader": """# Darth Vader

Darth Vader, born Anakin Skywalker, was one of the most feared figures in the galaxy. Once a brilliant Jedi Knight and hero of the Clone Wars, he was seduced by the Dark Side of the Force and became the enforcer of the Galactic Empire under Emperor Palpatine.

Anakin Skywalker was discovered as a young slave on Tatooine by Jedi Master Qui-Gon Jinn, who believed him to be the Chosen One prophesied to bring balance to the Force. He was trained by Obi-Wan Kenobi and became one of the most powerful Jedi in the Order.

However, Anakin's fear of losing his wife, Padmé Amidala, and his desire for power led him to the Dark Side. He became Darth Vader after pledging himself to Darth Sidious. In his transformation, he was severely injured in a duel with Obi-Wan Kenobi on the volcanic planet Mustafar and was forced to wear a life-sustaining suit of black armor.

As Darth Vader, he led the purge of the Jedi Order, executing Order 66 and hunting down surviving Jedi across the galaxy. He commanded the Imperial fleet aboard his flagship Star Destroyer and was directly involved in the construction and defense of the Death Star.

Despite his fall, Vader was ultimately redeemed by his son, Luke Skywalker, during the Battle of Endor. He destroyed Emperor Palpatine to save Luke, sacrificing his own life and fulfilling the prophecy of the Chosen One.""",

    "princess_leia": """# Princess Leia

Leia Organa, also known as Princess Leia, was a leader of the Rebel Alliance and one of the key figures in the fight against the Galactic Empire. She was born on the asteroid Polis Massa as the twin sister of Luke Skywalker, though the siblings were separated at birth to protect them from the Empire.

Raised as the adopted daughter of Bail Organa on the planet Alderaan, Leia became the youngest senator in the Galactic Senate. She secretly used her political position to funnel intelligence and resources to the Rebel Alliance.

Leia was captured by Darth Vader while transporting stolen plans for the Death Star. She was imprisoned aboard the battle station but was rescued by Luke Skywalker, Han Solo, and Chewbacca. She witnessed the destruction of her home planet Alderaan by the Death Star, an event that strengthened her resolve to fight the Empire.

Throughout the war, Leia proved herself as a capable military strategist and diplomat. She commanded Rebel forces during the Battle of Hoth and played a crucial role in the Battle of Endor, where she helped disable the shield generator protecting the second Death Star.

After the fall of the Empire, Leia became a key political leader in the New Republic. She was also Force-sensitive and eventually received some Jedi training. Her relationship with Han Solo resulted in a son, who would later become Kylo Ren.""",

    "han_solo": """# Han Solo

Han Solo was a smuggler, pilot, and eventually a hero of the Rebel Alliance. Born on the planet Corellia, he grew up on the streets and became one of the most skilled pilots in the galaxy. His ship, the Millennium Falcon, was legendary for its speed and maneuverability despite its battered appearance.

Han's co-pilot was the Wookiee Chewbacca, whom he freed from Imperial slavery. This act created a life debt between them, and Chewbacca became Han's loyal companion for decades.

Han Solo first became involved with the Rebellion when he accepted a charter to transport Luke Skywalker, Obi-Wan Kenobi, and the droids R2-D2 and C-3PO from Tatooine to Alderaan. The mission led him into the heart of the Death Star, where he helped rescue Princess Leia.

Despite initially motivated by money, Han returned to fight in the Battle of Yavin, where his last-second intervention allowed Luke to destroy the Death Star. He was awarded the rank of General in the Rebel Alliance.

Han was captured by Boba Fett and frozen in carbonite at Cloud City on Bespin, delivered to Jabba the Hutt as payment for an old debt. He was eventually rescued by Luke Skywalker and Princess Leia.

During the Battle of Endor, Han led the ground assault team that destroyed the shield generator protecting the second Death Star, a mission critical to the Rebel victory.""",

    "obi_wan_kenobi": """# Obi-Wan Kenobi

Obi-Wan Kenobi was a legendary Jedi Master who served the Galactic Republic during its final years and later guided the next generation of Jedi. He was trained as a Padawan by Qui-Gon Jinn and later became the master of Anakin Skywalker.

During the Clone Wars, Obi-Wan served as a General in the Republic army, fighting alongside his former Padawan Anakin Skywalker and Clone Troopers against the Separatist forces led by Count Dooku and General Grievous. He was known for his diplomatic skills and mastery of defensive Lightsaber combat.

The fall of the Republic was devastating for Obi-Wan. He was forced to confront his former Padawan on Mustafar after Anakin turned to the Dark Side and became Darth Vader. The duel left Anakin severely wounded and forced into a life-sustaining suit.

After the rise of the Galactic Empire and the execution of Order 66, Obi-Wan went into hiding on Tatooine, where he watched over the infant Luke Skywalker from a distance. He lived as a hermit in the desert, known to the locals as Old Ben.

Years later, Obi-Wan was found by Luke and agreed to train him in the ways of the Force. He sacrificed himself in a duel with Darth Vader aboard the Death Star, becoming one with the Force. He continued to guide Luke as a Force spirit throughout the war against the Empire.""",

    "yoda": """# Yoda

Yoda was the oldest and most powerful Jedi Master in the history of the Jedi Order. Standing less than a meter tall with green skin and pointed ears, his species and home planet remained a mystery throughout his long life of over 900 years.

As the Grand Master of the Jedi Council, Yoda was responsible for training generations of Jedi. He was renowned for his wisdom, his deep connection to the Force, and his surprising skill in Lightsaber combat despite his small size.

During the Clone Wars, Yoda served as a General, leading Clone Troopers in key battles. He sensed the growing darkness in the Force and the threat posed by the Sith but was unable to prevent the fall of the Republic.

When Emperor Palpatine executed Order 66 and declared himself ruler of the new Galactic Empire, Yoda confronted him in the Galactic Senate chamber. Though the battle was fierce, Yoda was unable to defeat the Sith Lord and was forced to flee into exile.

Yoda retreated to the remote swamp planet Dagobah, where he lived in seclusion for nearly two decades. There, he was eventually found by Luke Skywalker, whom he trained in the ways of the Force. Yoda passed critical knowledge to Luke before dying peacefully and becoming one with the Force.

Yoda's teachings emphasized patience, discipline, and the importance of letting go of attachment. His famous words, including his unique syntax, became legendary across the galaxy.""",

    "emperor_palpatine": """# Emperor Palpatine

Emperor Palpatine, also known as Darth Sidious, was the Dark Lord of the Sith who orchestrated the fall of the Galactic Republic and the rise of the Galactic Empire. He was one of the most cunning and powerful Force users in galactic history.

Palpatine rose to power as a senator from the planet Naboo, manipulating political events to become Supreme Chancellor of the Republic. Behind the scenes, he was the Sith Master who trained Darth Maul, Count Dooku, and ultimately Darth Vader as his apprentices.

He engineered the Clone Wars as a means to consolidate power, playing both sides of the conflict. The war weakened the Republic and the Jedi Order simultaneously, allowing him to execute his master plan.

With the execution of Order 66, Palpatine ordered the Clone Army to turn against the Jedi, wiping out most of the Order in a single stroke. He then declared himself Emperor and transformed the Republic into the Galactic Empire.

As Emperor, Palpatine ruled through fear and military might, building superweapons like the Death Star to maintain control. He dissolved the Galactic Senate and placed regional governors in direct control of territories.

Palpatine's reign ended during the Battle of Endor, when Darth Vader turned against him to save his son, Luke Skywalker. Vader threw the Emperor into the reactor shaft of the second Death Star, killing him.""",

    "chewbacca": """# Chewbacca

Chewbacca was a legendary Wookiee warrior from the planet Kashyyyk and the loyal co-pilot of Han Solo aboard the Millennium Falcon. Standing over two meters tall with brown fur and incredible strength, he was an imposing figure who communicated through growls and roars in the Wookiee language called Shyriiwook.

During the Clone Wars, Chewbacca fought alongside Yoda and the Republic forces in the defense of Kashyyyk against Separatist invasion. After the rise of the Empire, Wookiees were enslaved and Kashyyyk was occupied by Imperial forces.

Chewbacca was captured and enslaved by the Empire but was freed by Han Solo, a young Imperial officer who defected rather than participate in the enslavement of Wookiees. This act created a Wookiee life debt, and Chewbacca swore to remain at Han's side as his partner and protector.

Together, Han and Chewbacca became smugglers, operating the Millennium Falcon across the galaxy. They eventually joined the Rebel Alliance and became key figures in the war against the Empire.

Chewbacca participated in nearly every major battle of the Rebellion, including the Battle of Yavin, the Battle of Hoth, and the Battle of Endor. On Endor, he befriended the native Ewoks and helped turn their support to the Rebel cause.

Known for his fierce loyalty, mechanical skills, and prowess in combat, Chewbacca was decorated as a hero of the Rebel Alliance.""",

    "r2d2_c3po": """# R2-D2 and C-3PO

R2-D2 and C-3PO were two droids whose adventures spanned decades of galactic history. Despite their vastly different personalities, they formed one of the most famous partnerships in the galaxy.

R2-D2 was an astromech droid known for his resourcefulness, bravery, and loyalty. Small and barrel-shaped, he communicated through beeps and whistles. R2-D2 served in many critical roles: he carried the stolen Death Star plans that helped the Rebel Alliance, repaired ships in the heat of battle, and stored vital information including a hologram message from Princess Leia.

C-3PO was a protocol droid built by Anakin Skywalker on Tatooine. Fluent in over six million forms of communication, he served as a translator and diplomat. Despite his anxious personality and constant complaints about danger, C-3PO proved invaluable in negotiations and cultural situations.

Together, the two droids played crucial roles in the Clone Wars, serving alongside the Jedi. After the fall of the Republic, they came into the possession of Captain Antilles aboard the Tantive IV, and eventually found their way to Luke Skywalker on Tatooine.

R2-D2 and C-3PO participated in every major event of the Rebellion: the Battle of Yavin, the rescue at Cloud City on Bespin, and the Battle of Endor. On Endor, C-3PO was worshipped as a deity by the Ewoks, which helped secure their alliance.

Their unwavering partnership through wars, regime changes, and galactic upheaval made them legendary figures in their own right.""",

    "boba_fett": """# Boba Fett

Boba Fett was the most feared Bounty Hunter in the galaxy. He wore distinctive Mandalorian armor painted in green and red, equipped with a jetpack, wrist-mounted weapons, and an array of concealed tools designed for capturing or eliminating targets.

Boba was the unaltered clone of Jango Fett, the template for the Clone Army of the Republic. While all other clones were modified for obedience and accelerated aging, Boba was raised as Jango's son on the ocean planet Kamino.

When Jango Fett was killed by Jedi Master Mace Windu during the Battle of Geonosis, the young Boba was left orphaned. He inherited his father's ship, Slave I, and his Mandalorian armor, and began a career as a Bounty Hunter.

Boba Fett's reputation grew as he took on increasingly dangerous contracts. He worked for various crime lords, including Jabba the Hutt, and for the Galactic Empire itself. His most famous mission was the capture of Han Solo.

Hired by Darth Vader to track down the Millennium Falcon, Boba Fett successfully followed Han Solo to Cloud City on Bespin. After Han was frozen in carbonite, Boba transported him to Jabba the Hutt on Tatooine for a substantial bounty.

Despite falling into the Sarlacc pit during the rescue of Han Solo near Jabba's palace, Boba Fett survived. He later reclaimed his armor and established himself as a leader on Tatooine.""",

    "lando_calrissian": """# Lando Calrissian

Lando Calrissian was a charismatic gambler, businessman, and eventually a hero of the Rebel Alliance. Known for his charm, his cape collection, and his smooth-talking personality, Lando played a significant role in the war against the Galactic Empire.

Lando originally won the Millennium Falcon in a card game from its previous owner, though he later lost it to Han Solo in another game. Despite this, Lando and Han remained friends, though their relationship was occasionally strained.

Lando became the administrator of Cloud City, a mining colony floating in the atmosphere of the gas giant Bespin. When Darth Vader arrived and threatened to shut down the city, Lando was forced to betray Han Solo and Princess Leia in exchange for the city's safety.

Regretting his betrayal, Lando helped Princess Leia and Chewbacca escape Cloud City and joined the Rebel Alliance. He assisted in the rescue of Han Solo from Jabba the Hutt's palace on Tatooine.

During the Battle of Endor, Lando served as a General in the Rebel Alliance, piloting the Millennium Falcon in the assault on the second Death Star. He flew into the superstructure of the battle station and destroyed its reactor core, a feat of piloting skill that helped secure the Rebel victory.

After the war, Lando pursued various business ventures across the galaxy, though he remained connected to the heroes of the Rebellion.""",

    "padme_amidala": """# Padmé Amidala

Padmé Amidala was the Queen and later Senator of the planet Naboo, a skilled diplomat, and a passionate advocate for democracy. She played a central role in the politics of the Galactic Republic during its final years.

At the age of fourteen, Padmé was elected Queen of Naboo. During her reign, the Trade Federation blockaded and invaded her planet. She escaped to Coruscant to plead her case before the Galactic Senate, where she met Anakin Skywalker as a young boy for the first time.

Unable to get the Senate to act, Padmé returned to Naboo and organized a resistance that liberated the planet. Her leadership during the crisis earned her the lasting loyalty of the people of Naboo.

After her term as Queen, Padmé became a Senator representing Naboo in the Galactic Senate on Coruscant. She was a vocal opponent of military escalation and the creation of a Clone Army, advocating for peaceful diplomatic solutions.

During the Clone Wars, Padmé secretly married Anakin Skywalker in a ceremony on Naboo. Their relationship was forbidden by the Jedi Code, which prohibited attachment. She continued her political work while supporting the Republic's war effort.

Padmé died shortly after giving birth to twins, Luke Skywalker and Leia Organa, heartbroken over Anakin's fall to the Dark Side and his transformation into Darth Vader. Her children were hidden from the Empire and separated at birth to protect them.""",

    "mace_windu": """# Mace Windu

Mace Windu was a senior member of the Jedi Council and one of the most powerful Jedi Masters of his era. He was distinguished by his use of a rare purple Lightsaber, a unique weapon in the Jedi Order where blue and green were the standard colors.

Mace Windu was known for his mastery of Vaapad, a dangerous Lightsaber combat form that channeled the user's inner darkness into a weapon without allowing it to consume them. This made him one of the most formidable fighters in the Order.

As a member of the Jedi Council, Mace was involved in many of the critical decisions that shaped the Republic's final years. He was initially reluctant to train Anakin Skywalker, sensing a dangerous level of fear and attachment in the boy.

During the Clone Wars, Mace Windu served as a General, leading Clone Troopers in battle. He personally led the assault on Geonosis that sparked the war, defeating Jango Fett in combat.

When the Jedi Council discovered that Chancellor Palpatine was secretly the Sith Lord Darth Sidious, Mace Windu led a team of Jedi to arrest him. In the confrontation, Mace overpowered Palpatine in a Lightsaber duel, nearly defeating the Sith Lord.

However, Anakin Skywalker intervened at the crucial moment, cutting off Mace's hand. Palpatine used the opportunity to blast Mace with Force lightning, hurling him out of the window of his office. Mace Windu's death marked a turning point in the fall of the Jedi Order.""",

    "count_dooku": """# Count Dooku

Count Dooku, also known as Darth Tyranus, was a former Jedi Master who became a Sith Lord and the political leader of the Separatist movement during the Clone Wars. He was one of the most skilled duelists in galactic history.

Born into a noble family on the planet Serenno, Dooku was trained as a Jedi by Yoda himself. He was a talented and respected member of the Order, known for his elegant fighting style and intellectual approach to the Force.

Disillusioned with the corruption of the Galactic Republic and the Jedi Council's complacency, Dooku left the Jedi Order. He was secretly recruited by Darth Sidious and became the Sith apprentice Darth Tyranus.

Count Dooku orchestrated the creation of the Separatist Alliance, uniting corporate entities and planetary systems that were dissatisfied with the Republic. This political movement served as the basis for the Clone Wars, which was secretly engineered by Darth Sidious.

Dooku also secretly arranged the creation of the Clone Army on the planet Kamino, using Jango Fett as the genetic template. This army would later become the instrument of the Jedi's destruction through Order 66.

During the Clone Wars, Dooku led Separatist forces and trained assassins such as Asajj Ventress. He fought several duels with Jedi, including Obi-Wan Kenobi, Anakin Skywalker, and Yoda. He was eventually defeated and killed by Anakin Skywalker at the urging of Palpatine, who had no further use for his apprentice.""",

    "qui_gon_jinn": """# Qui-Gon Jinn

Qui-Gon Jinn was a wise and unconventional Jedi Master who discovered young Anakin Skywalker and believed him to be the Chosen One prophesied to bring balance to the Force. He was known for his independent thinking, often disagreeing with the Jedi Council.

Qui-Gon was trained as a Padawan by Count Dooku, though their paths diverged significantly in later years. He later trained Obi-Wan Kenobi as his own Padawan, passing on his deep understanding of the living Force.

During a diplomatic mission to Naboo to resolve a trade dispute, Qui-Gon and Obi-Wan discovered the return of the Sith when they were attacked by Darth Maul. This encounter was the first confirmed Sith activity in nearly a thousand years.

On Tatooine, Qui-Gon discovered Anakin Skywalker, a young slave with an extraordinarily strong connection to the Force. He won the boy's freedom through a bet on a podrace and brought him before the Jedi Council, requesting that Anakin be trained as a Jedi.

The Jedi Council refused, sensing danger in Anakin's future. However, Qui-Gon remained convinced of the boy's destiny and declared he would train Anakin regardless.

Qui-Gon Jinn was killed by Darth Maul during the Battle of Naboo, becoming the first Jedi to fall to a Sith in a thousand years. With his dying breath, he asked Obi-Wan to promise to train Anakin. Qui-Gon later discovered the secret of preserving consciousness after death, becoming one of the first Force spirits.""",

    # ── Локации (10) ─────────────────────────────────────────

    "tatooine": """# Tatooine

Tatooine was a harsh desert planet located in the Outer Rim of the galaxy, orbiting twin suns. Despite its remote location and barren landscape, it played a surprisingly important role in galactic history.

The planet's economy was based primarily on moisture farming, where devices called moisture vaporators extracted water from the dry air. The largest settlement was Mos Eisley, a spaceport known as a haven for smugglers, Bounty Hunters, and other outlaws. The Mos Eisley Cantina was one of the most infamous gathering places in the Outer Rim.

Tatooine was controlled by Hutt crime lords, particularly Jabba the Hutt, who ruled from a palace in the desert. The planet was outside Republic and later Imperial jurisdiction, making it a lawless frontier world.

The planet was home to indigenous species including the Jawas, small scavengers who traded in droids and salvaged technology, and the Tusken Raiders, also known as Sand People, fierce nomadic warriors who roamed the deserts.

Tatooine was the birthplace of Anakin Skywalker, who lived there as a slave before being discovered by Jedi Master Qui-Gon Jinn. Years later, Anakin's son Luke Skywalker was raised on the planet by his uncle and aunt on a moisture farm.

After the fall of the Republic, Obi-Wan Kenobi went into exile on Tatooine, watching over the young Luke from a distance. The planet served as the starting point for Luke's journey to become a Jedi Knight.""",

    "coruscant": """# Coruscant

Coruscant was the political and cultural capital of the galaxy, serving as the seat of government for both the Galactic Republic and later the Galactic Empire. The entire surface of the planet was covered by one continuous city, with buildings stretching kilometers into the sky.

The planet was home to trillions of beings from thousands of species, making it the most diverse and densely populated world in the galaxy. Its lower levels were dark, dangerous, and lawless, while the upper levels housed the political elite and wealthy citizens.

The Galactic Senate was headquartered on Coruscant in a massive rotunda where representatives from thousands of star systems debated policy. It was here that Palpatine rose to power, manipulating senators to grant him emergency powers during the Clone Wars.

The Jedi Temple, the headquarters of the Jedi Order, was also located on Coruscant. This massive complex housed training facilities, the Jedi Archives, and the Jedi Council chambers. It was a center of learning and meditation for thousands of years.

After the execution of Order 66, the Jedi Temple was attacked by Darth Vader and the Clone Army. The temple was damaged and later repurposed by the Empire as the Imperial Palace.

Under the Empire, Coruscant was renamed Imperial Center and became the symbol of Imperial power. The planet's vast infrastructure was repurposed to serve the military-industrial complex of the Galactic Empire.""",

    "hoth": """# Hoth

Hoth was a remote ice planet in the Outer Rim that served as the location of the Rebel Alliance's secret Echo Base. The planet's extreme cold temperatures, reaching far below freezing, made it one of the most inhospitable worlds in the galaxy.

The surface of Hoth was covered in ice and snow, with frequent blizzards and sub-zero temperatures. The planet's wildlife included tauntauns, large reptilian creatures used by the Rebels as mounts, and wampas, fearsome predatory ice creatures that lived in caves.

The Rebel Alliance established Echo Base on Hoth after being forced to evacuate their previous base. The facility was carved into the ice and rock of a mountain range, providing natural concealment from Imperial sensors.

The Battle of Hoth was one of the most significant engagements of the war. The Galactic Empire discovered the Rebel base and launched a ground assault using massive AT-AT walkers, heavily armored war machines that advanced across the frozen plains.

Despite fierce resistance from Rebel snowspeeder pilots and ground troops, the base was overrun. Han Solo and Princess Leia escaped in the Millennium Falcon, while Luke Skywalker departed in his X-wing for Dagobah to train with Jedi Master Yoda.

The evacuation of Hoth was a devastating blow to the Rebellion, scattering their forces across the galaxy. However, the sacrifice of the rear guard allowed most of the Rebel fleet and personnel to escape.""",

    "endor": """# Endor

Endor was a forested moon orbiting a gas giant planet in the Outer Rim. Covered in ancient forests with massive trees towering hundreds of meters high, it was the homeworld of the Ewoks, a species of small furry beings who lived in treetop villages.

The Ewoks were a primitive but clever species, using stone-age technology including spears, bows, and catapults. Despite their small size and low-tech weapons, they were fierce warriors who defended their forests against threats.

The Galactic Empire chose Endor as the construction site for the second Death Star, which orbited the moon. A shield generator was built on the moon's surface to protect the battle station during construction, guarded by a garrison of Stormtroopers.

The Battle of Endor was the decisive engagement of the war against the Empire. The Rebel Alliance launched a coordinated attack: a ground team led by Han Solo would destroy the shield generator while the fleet, led by Lando Calrissian in the Millennium Falcon, would attack the Death Star.

On the surface, the Rebel team was captured by Stormtroopers but was saved by the Ewoks, who attacked the Imperial forces with primitive weapons, traps, and guerrilla tactics. Their intervention was crucial to the destruction of the shield generator.

In space, once the shields fell, Lando piloted the Millennium Falcon into the Death Star's superstructure and destroyed the reactor core. The resulting explosion destroyed the second Death Star, along with Emperor Palpatine, marking the end of the Galactic Empire's reign.""",

    "naboo": """# Naboo

Naboo was a beautiful and peaceful planet in the Mid Rim known for its rolling green hills, deep oceans, and elegant architecture. It was the homeworld of both the human Naboo people and the amphibious Gungan species, who lived in underwater cities.

The capital city, Theed, was famous for its stunning classical architecture, with domed buildings and grand plazas overlooking waterfalls. The Royal Palace of Theed served as the seat of the elected monarch of Naboo.

Naboo was significant in galactic politics as the homeworld of two of the most important political figures: Padmé Amidala, who served as both Queen and Senator, and Palpatine, who rose from Senator to Supreme Chancellor and eventually Emperor.

The planet was invaded by the Trade Federation in a dispute over trade taxation. Queen Padmé Amidala led the resistance that liberated the planet, an event that also saw the first return of the Sith in a millennium when Darth Maul attacked the Jedi defenders.

The Gungans, led by Boss Nass, formed an alliance with the Naboo humans during the invasion, combining their forces to defeat the Trade Federation's droid army. The Battle of Naboo marked the beginning of a new era of cooperation between the two species.

Naboo was also the site of the secret wedding between Padmé Amidala and Anakin Skywalker, a ceremony that would have far-reaching consequences for the entire galaxy.""",

    "kashyyyk": """# Kashyyyk

Kashyyyk was the forested homeworld of the Wookiees, located in the southwestern quadrant of the galaxy. The planet was covered in massive wroshyr trees that grew hundreds of meters tall, creating a layered ecosystem from the dangerous Shadowlands at the forest floor to the sunlit canopy where the Wookiees built their cities.

Wookiees were tall, powerfully built beings covered in thick fur, known for their strength, loyalty, and technical skill. Despite their primitive appearance, they were sophisticated engineers who built advanced technology from natural materials, including their distinctive bowcaster weapons.

The Wookiee civilization centered around tree-cities built in the upper branches of the wroshyr trees. The capital, Rwookrrorro, was a marvel of organic architecture integrated into the living forest.

During the Clone Wars, Kashyyyk was invaded by Separatist forces. The Wookiees fought alongside Republic Clone Troopers, with Jedi Master Yoda personally commanding the defense. The battle was one of the last engagements before the fall of the Republic.

After the rise of the Empire, Kashyyyk was one of the first planets to be subjugated. The Wookiees were enslaved and forced to work in Imperial labor camps, mines, and construction projects, including the construction of the Death Star.

The liberation of Kashyyyk became a rallying cause for the Rebel Alliance, and the Wookiees were among the most dedicated fighters against the Empire.""",

    "mustafar": """# Mustafar

Mustafar was a volcanic planet located in the Outer Rim, characterized by rivers of lava, erupting volcanoes, and an atmosphere thick with ash and toxic gases. Despite its hostile environment, it was rich in valuable minerals, making it a target for mining operations.

The planet was controlled by the Separatist Alliance during the Clone Wars, with its mining facilities producing materials for the war effort. The headquarters of the Separatist Council was relocated to Mustafar near the end of the war.

Mustafar's most significant moment in history was the duel between Obi-Wan Kenobi and Anakin Skywalker. After Anakin's fall to the Dark Side and his role in the execution of Order 66, Obi-Wan confronted his former Padawan in a devastating Lightsaber duel.

The fight raged across the planet's volcanic landscape, with both combatants leaping across platforms suspended over rivers of molten lava. The duel ended when Obi-Wan gained the high ground and severed Anakin's legs and arm with his Lightsaber.

Left burning on the banks of a lava river, Anakin was rescued by Emperor Palpatine and rebuilt as the cyborg Darth Vader, encased in the iconic black armor that would become a symbol of terror across the galaxy.

Mustafar later served as the location of Darth Vader's personal fortress, a towering castle built atop an ancient Sith cave. The fortress served as Vader's meditation chamber and base of operations when he was not commanding the Imperial fleet.""",

    "dagobah": """# Dagobah

Dagobah was a remote swamp planet in the Outer Rim that served as the hiding place of Jedi Master Yoda during his exile. The planet was covered in dense fog, murky swamps, tangled vegetation, and teeming with strange wildlife.

The planet's strong connection to the Force, particularly a powerful Dark Side nexus in a cave near Yoda's dwelling, made it difficult for the Empire to detect Yoda's presence. The overwhelming life energy of the planet's ecosystem created a natural concealment in the Force.

Yoda chose Dagobah as his exile location after his failure to defeat Emperor Palpatine during the fall of the Republic. He lived there for nearly twenty years in a small mud hut, meditating and maintaining his connection to the Force.

Luke Skywalker traveled to Dagobah after receiving a vision from the spirit of Obi-Wan Kenobi, who directed him to seek out Yoda for Jedi training. Luke's initial impression of the planet was negative, finding it dark, damp, and uninviting.

Yoda's training on Dagobah focused on mental discipline, meditation, and advanced Force techniques such as telekinesis. The most famous moment of training occurred when Yoda lifted Luke's sunken X-wing from the swamp using the Force, demonstrating that size matters not.

Dagobah also contained the Dark Side cave, where Luke had a vision of fighting Darth Vader, only to discover his own face behind Vader's mask. This vision foreshadowed the revelation that Vader was Luke's father.""",

    "bespin": """# Bespin

Bespin was a gas giant planet in the Outer Rim, notable for Cloud City, a floating city suspended in the planet's habitable atmospheric zone. The city was famous for its tibanna gas mining operations, a valuable resource used in Blaster technology and Hyperspace drives.

Cloud City was a beautiful metropolis floating among the clouds, with gleaming white buildings, plazas, and promenades. It maintained political neutrality during the war between the Empire and the Rebellion, operated under the administration of Lando Calrissian.

The city had a population of several million and featured luxury hotels, casinos, and commercial districts. Its isolation and neutral status made it a popular destination for those seeking to avoid the attention of the Galactic Empire.

Cloud City's neutrality was shattered when Darth Vader arrived with Imperial forces and forced Lando Calrissian to betray Han Solo and Princess Leia, who had come seeking repairs for the Millennium Falcon.

The carbon-freezing chamber of Cloud City became the site of one of the most dramatic moments in galactic history. Han Solo was frozen in carbonite as a test before Vader intended to use the process on Luke Skywalker.

It was also on Cloud City that Luke Skywalker confronted Darth Vader and learned the devastating truth: that Vader was his father, Anakin Skywalker. The revelation came during their Lightsaber duel, which ended with Luke losing his hand and escaping by falling down a ventilation shaft.""",

    "alderaan": """# Alderaan

Alderaan was a peaceful and prosperous planet known for its beauty, culture, and commitment to pacifism. Located in the Core Worlds, it was one of the founding members of the Galactic Republic and a center of art, education, and diplomacy.

The planet was characterized by mountain ranges, grasslands, and crystalline oceans. Its capital city, Aldera, was renowned for its elegant architecture and cultural institutions. The Royal House of Organa had governed the planet for generations.

Alderaan was represented in the Galactic Senate by Bail Organa, who secretly supported the Rebel Alliance. He adopted Princess Leia and raised her as his daughter, training her in both politics and the ideals of resistance against tyranny.

Alderaan had no planetary weapons and had disbanded its military, relying on diplomacy and its reputation as a peaceful world. This made its destruction all the more shocking and tragic.

The planet was destroyed by the Death Star as a demonstration of the battle station's power. Grand Moff Tarkin ordered the destruction to intimidate Princess Leia into revealing the location of the Rebel base. Despite her cooperation, Tarkin destroyed Alderaan regardless.

The destruction of Alderaan was felt across the galaxy as a disturbance in the Force. It galvanized support for the Rebel Alliance, as the Empire's willingness to destroy an entire peaceful planet proved that no one was safe under Imperial rule. The event became a symbol of Imperial tyranny.""",

    # ── Технологии и концепции (8) ────────────────────────────

    "the_force": """# The Force

The Force was a mystical energy field that connected all living things in the galaxy. It was generated by microscopic organisms called midi-chlorians that resided in the cells of all living beings. Those with a high midi-chlorian count were sensitive to the Force and could learn to manipulate it.

The Force had two primary aspects: the Light Side and the Dark Side. The Light Side was associated with peace, knowledge, serenity, and selflessness, while the Dark Side drew power from anger, fear, hatred, and aggression.

Jedi were the primary practitioners of the Light Side, using the Force for defense, knowledge, and protection. Their abilities included telekinesis, enhanced reflexes, precognition, mind influence, and healing. Advanced Jedi could also communicate with the spirits of deceased Force users.

The Sith were practitioners of the Dark Side, using the Force for domination and destruction. Their abilities included Force lightning, enhanced physical strength, and the power to manipulate and corrupt others. The Sith followed the Rule of Two: one master and one apprentice.

The concept of balance in the Force was central to the prophecy of the Chosen One, who was destined to bring balance by destroying the Sith. Anakin Skywalker was believed to be the Chosen One, a belief that drove many of the events that shaped the galaxy.

Force sensitivity was often hereditary, which is why the Skywalker family produced multiple powerful Force users across generations. The children of Anakin Skywalker, Luke and Leia, both inherited their father's strong connection to the Force.""",

    "lightsaber": """# Lightsaber

The Lightsaber was the signature weapon of the Jedi and the Sith, an elegant energy blade powered by a kyber crystal that could cut through virtually any material. Each Lightsaber was personally constructed by its wielder as part of their training, making it a deeply personal weapon.

The blade of a Lightsaber was formed by a plasma beam contained in a magnetic field, projected from a metal hilt about 25 centimeters long. The color of the blade was determined by the kyber crystal used in its construction. Jedi typically wielded blue or green blades, while Sith used synthetic red crystals that produced crimson blades.

Lightsaber combat was a highly developed martial art with multiple recognized forms. Form I (Shii-Cho) was the most basic, while more advanced forms included Form II (Makashi), favored by Count Dooku for its precision; Form III (Soresu), the defensive form mastered by Obi-Wan Kenobi; and Form IV (Ataru), the acrobatic form used by Yoda.

The Lightsaber could deflect Blaster bolts, making Jedi nearly invulnerable to ranged weapons when wielded skillfully. Some Jedi, like Mace Windu, were known for redirecting deflected bolts back at attackers.

Constructing a Lightsaber required a deep connection to the Force. Younglings in the Jedi Temple would travel to the ice planet Ilum to harvest their kyber crystals as part of a rite of passage called the Gathering.

Notable Lightsabers in history included the Skywalker family Lightsaber, built by Anakin Skywalker and later wielded by Luke Skywalker, and the ancient Darksaber, a unique Lightsaber with a flat black blade that held great significance in Mandalorian culture.""",

    "death_star": """# Death Star

The Death Star was the Galactic Empire's ultimate weapon, a moon-sized battle station capable of destroying an entire planet with a single blast from its superlaser. It represented the doctrine of rule through fear that characterized Imperial military strategy.

The concept for the Death Star originated during the Clone Wars, designed by Separatist engineers on Geonosis. After the rise of the Empire, construction was carried out in secret over many years, using enslaved populations including Wookiees from Kashyyyk.

The first Death Star was approximately 160 kilometers in diameter and housed over a million personnel, including military officers, Stormtroopers, pilots, and support staff. It was equipped with thousands of turbolaser batteries, TIE Fighter hangars, and its primary superlaser weapon.

The superlaser drew power from massive kyber crystals and could focus enough energy to shatter a planet's core. Its first operational use was the destruction of Alderaan, an act that shocked the galaxy and galvanized the Rebel Alliance.

However, the Death Star had a critical vulnerability: a small thermal exhaust port that led directly to the main reactor. The Rebel Alliance obtained the plans revealing this weakness and launched an attack during the Battle of Yavin.

Luke Skywalker, guided by the Force, fired the shot that destroyed the first Death Star. The Empire later constructed a second Death Star, larger and with its vulnerability corrected, but it was destroyed during the Battle of Endor while still under construction.""",

    "millennium_falcon": """# Millennium Falcon

The Millennium Falcon was a modified YT-1300 Corellian light freighter and one of the most famous ships in the galaxy. Despite its battered and worn appearance, it was one of the fastest ships ever built, capable of making the Kessel Run in less than twelve parsecs.

Originally a stock freighter, the Millennium Falcon was heavily modified with military-grade shields, concealed Blaster cannons, and a hyperdrive system that could outrun Imperial Star Destroyers. Its modifications were largely illegal, reflecting the ship's history in the smuggling trade.

The ship passed through several owners before being won by Lando Calrissian in a game of sabacc. Lando later lost it to Han Solo in another card game, and it became Han's most prized possession.

Han Solo and Chewbacca used the Millennium Falcon for smuggling operations across the galaxy. The ship's speed and Han's piloting skills made them one of the most successful smuggling teams in the Outer Rim.

The Millennium Falcon played a crucial role in the Rebellion. It carried Luke Skywalker, Obi-Wan Kenobi, and the droids from Tatooine to Alderaan, was present at the Battle of Yavin, escaped from the Empire during the Battle of Hoth, and was central to the victories at both Battles of Endor.

During the Battle of Endor, Lando Calrissian piloted the Millennium Falcon into the superstructure of the second Death Star and destroyed the reactor, a maneuver that required extraordinary piloting skill and contributed to the decisive Rebel victory.""",

    "jedi_order": """# Jedi Order

The Jedi Order was an ancient monastic organization of Force-sensitive individuals dedicated to protecting peace and justice in the galaxy. For over a thousand generations, the Jedi served as guardians of the Galactic Republic.

The Jedi were headquartered at the Jedi Temple on Coruscant, a massive structure that housed training facilities, the Jedi Archives, meditation chambers, and the Jedi Council chamber at its summit. The temple was a center of learning where Younglings, Padawans, and Knights studied the ways of the Force.

The hierarchy of the Jedi Order consisted of several ranks. Younglings were Force-sensitive children brought to the temple for initial training. Padawans were apprenticed to a Jedi Knight or Master for individual training. Upon completing trials, a Padawan became a Jedi Knight. The most wise and powerful Knights could be elevated to the rank of Jedi Master.

The Jedi Council, comprising twelve of the wisest Jedi Masters, governed the Order. Notable members included Yoda, Mace Windu, and Obi-Wan Kenobi. The Council made decisions about training, missions, and the interpretation of the Jedi Code.

The Jedi Code emphasized selflessness, discipline, and detachment. Jedi were forbidden from forming personal attachments, a rule that contributed to Anakin Skywalker's fall to the Dark Side when he could not reconcile his love for Padmé Amidala with the Code.

The Jedi Order was nearly destroyed by Order 66, when Clone Troopers turned on their Jedi commanders across the galaxy. Only a handful of Jedi survived, including Yoda and Obi-Wan Kenobi, who went into hiding to preserve the Order's legacy.""",

    "sith_order": """# Sith Order

The Sith Order was an ancient order of Dark Side Force users, the eternal enemies of the Jedi. Founded thousands of years before the rise of the Galactic Empire, the Sith sought to dominate the galaxy through the power of the Dark Side.

The Sith philosophy was based on the pursuit of power through passion, strength, and domination. Their code, in direct opposition to the Jedi, embraced emotion: "Peace is a lie, there is only passion. Through passion I gain strength. Through strength I gain power. Through power I gain victory."

After a devastating civil war among the Sith nearly destroyed them, a Sith Lord named Darth Bane established the Rule of Two: there shall be only two Sith at any time, a master and an apprentice. This ensured that each generation of Sith was stronger than the last, as the apprentice would eventually challenge and replace the master.

The Sith operated in secrecy for a thousand years, hiding from the Jedi while building their influence. This culminated in the plan executed by Darth Sidious (Emperor Palpatine), who manipulated events to destroy the Jedi Order and establish the Galactic Empire.

Notable Sith Lords included Darth Sidious, the mastermind who became Emperor; Darth Vader, his enforcer and the fallen Chosen One; Darth Maul, the fearsome warrior who killed Qui-Gon Jinn; and Count Dooku (Darth Tyranus), the former Jedi who led the Separatist movement.

The Sith Order's millennia-long plan succeeded when Darth Sidious eliminated the Jedi and ruled the galaxy, but was ultimately undone by the redemption of Darth Vader, who destroyed his master to save his son Luke Skywalker.""",

    "galactic_empire": """# Galactic Empire

The Galactic Empire was the authoritarian government that replaced the Galactic Republic, ruling the galaxy through fear and military might for over two decades. It was established by Emperor Palpatine at the conclusion of the Clone Wars.

The transformation from Republic to Empire was accomplished through political manipulation. Palpatine used the Clone Wars to accumulate emergency powers, and when the war ended, he declared himself Emperor, claiming that the Jedi had attempted a coup. The Galactic Senate initially remained as an advisory body but was eventually dissolved.

The Empire maintained control through its massive military forces, including Star Destroyers, TIE Fighters, Stormtroopers, and ultimately the Death Star. Regional governors called Moffs were appointed to oversee sectors, while Grand Moffs controlled larger territories.

The Empire's military doctrine was based on the Tarkin Doctrine, named after Grand Moff Tarkin, which advocated ruling through fear of overwhelming force rather than through loyalty or legitimacy. The Death Star was the ultimate expression of this doctrine.

Under Imperial rule, many species were persecuted, and planets like Kashyyyk were subjugated and their populations enslaved. The Empire's human-centric policies marginalized non-human species and concentrated power among a small human elite.

The Empire's downfall began with the destruction of the first Death Star at the Battle of Yavin and culminated in the Battle of Endor, where the second Death Star was destroyed and Emperor Palpatine was killed. The Empire fractured into remnant factions after the defeat.""",

    "rebel_alliance": """# Rebel Alliance

The Rebel Alliance, formally known as the Alliance to Restore the Republic, was a resistance movement that fought against the tyranny of the Galactic Empire. It was formed by a coalition of senators, military leaders, and ordinary citizens who believed in the restoration of democratic governance.

The Alliance was founded by key political figures including Bail Organa of Alderaan, Mon Mothma of Chandrila, and other senators who secretly opposed Palpatine's growing power. They built a network of cells and sympathizers across the galaxy.

The Rebel military consisted of a fleet of cruisers, frigates, and starfighters, primarily X-wings and other older designs that could not match the Empire's Star Destroyers in direct combat. The Alliance relied on hit-and-run tactics, intelligence operations, and strategic strikes against key targets.

The Rebel Alliance's greatest victory was the destruction of the first Death Star at the Battle of Yavin. Luke Skywalker's shot, guided by the Force, proved that the Empire was not invincible and inspired many more systems to join the Rebellion.

The Alliance suffered a devastating defeat at the Battle of Hoth, when the Empire discovered and destroyed Echo Base. However, the Rebels regrouped and launched a decisive assault during the Battle of Endor.

At Endor, a coordinated attack destroyed the second Death Star and killed Emperor Palpatine. This victory broke the back of the Empire and led to the formation of the New Republic. Key heroes of the Alliance included Luke Skywalker, Princess Leia, Han Solo, Lando Calrissian, and the loyal droids R2-D2 and C-3PO.""",
}


def load_terms_map(path: Path) -> list[tuple[str, str]]:
    """Загружает словарь замен, сортирует по длине ключа (длинные первыми)."""
    data: dict[str, str] = json.loads(path.read_text(encoding="utf-8"))
    return sorted(data.items(), key=lambda x: len(x[0]), reverse=True)


def apply_replacements(text: str, terms: list[tuple[str, str]]) -> str:
    """Заменяет все термины в тексте с учётом границ слов."""
    for original, replacement in terms:
        pattern = re.compile(rf"\b{re.escape(original)}\b", re.IGNORECASE)
        text = pattern.sub(replacement, text)
    return text


def main() -> None:
    if not TERMS_FILE.exists():
        raise SystemExit(f"terms_map.json не найден: {TERMS_FILE}")

    terms = load_terms_map(TERMS_FILE)
    KB_DIR.mkdir(parents=True, exist_ok=True)

    for filename, content in DOCUMENTS.items():
        replaced = apply_replacements(content.strip(), terms)
        out_path = KB_DIR / f"{filename}.md"
        out_path.write_text(replaced, encoding="utf-8")

    print(f"Сгенерировано документов: {len(DOCUMENTS)}")
    print(f"Директория: {KB_DIR.resolve()}")


if __name__ == "__main__":
    main()
