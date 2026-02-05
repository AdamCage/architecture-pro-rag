# RAG Bot — Демонстрация работы

Дата: 2026-02-05 21:29 UTC

| Параметр | Значение |
|---|---|
| LLM | gemma3:1b (Ollama) |
| Embeddings | embeddinggemma (Ollama) |
| Vector DB | FAISS |
| Top-K | 3 |
| Relevance Threshold | 1.15 (L2) |

## Успешные ответы

### 1. Who is Kael Vorthan?

**Ответ:**

```
Step 1: The context describes Kael Vorthan as a hero of the Covenant of Light.
Step 2: He was decorated as a hero and involved in numerous battles.
Step 3: He confronted Xarn Velgor and learned about his father, Aren Vorthan.
Step 4: The revelation of his father’s identity was during an Aetherblade duel.
Step 5: He lost his hand and escaped by falling down a ventilation shaft.
Step 6: Zhael trained Kael and passed crucial knowledge.
Step 7: Zhael’s teachings emphasized patience, discipline, and letting go of attachment.
Answer: Kael Vorthan was a hero of the Covenant of Light, decorated for his involvement in numerous battles, and confronted Xarn Velgor to learn about his father, Aren Vorthan.

Sources: chewbacca.md, bespin.md, yoda.md
```

### 2. What is the Aether?

**Ответ:**

```
Step 1: The context describes the Aether as a mystical energy field.
Step 2: It’s connected to living beings and midi-chlorians.
Step 3: It has two aspects: Radiant Path and Shadow Path.
Step 4: The Aetherblade deflects Arc Projector bolts.
Step 5: Luminari are practitioners of the Radia.
Step 6: The Aetherblade is a weapon created by the Vorthan family.
Step 7: The Aetherblade is a key component of the prophecy.
Step 8: The Umbral use the Aether for domination.
Step 9: The Umbral follow the Rule of Two.
Answer: The Aether was a mystical energy field that connected all living beings and midi-chlorians, and it has two aspects: the Radiant Path and the Shadow Path. It’s used to deflect Arc Projector bolts and is a key component of the prophecy.

Sources: the_force.md, lightsaber.md
```

### 3. What happened during the Battle of Verdania?

**Ответ:**

```
Step 1: The context describes Grothak’s role in the Battle of Verdania.
Step 2: He befriended the Verdlings and helped the Covenant.
Step 3: He participated in numerous battles and played a crucial role in the Covenant’s victory.
Step 4: He piloted the Eclipse Runner and destroyed the second Void Core.
Answer: During the Battle of Verdania, Grothak led the ground assault team that destroyed the shield generator protecting the second Void Core, a mission critical to the Covenant victory.

Sources: han_solo.md, chewbacca.md, millennium_falcon.md
```

### 4. Describe the planet Solhara

**Ответ:**

```
Step 1: The context describes Seranith as a peaceful and prosperous planet.
Step 2: It is known for its beauty, culture, and commitment to pacifism.
Step 3: It is located in the Core Worlds.
Step 4: It was one of the founding members of the Commonwealth of Realms.
Step 5: It was characterized by mountain ranges, grasslands, and crystalline oceans.
Step 6: Its capital city, Aldera, was renowned for its elegant architecture and cultural institutions.
Step 7: The Royal House of Organa governed the planet for generations.
Answer: Seranith was a peaceful and prosperous planet known for its beauty, culture, and commitment to pacifism, located in the Core Worlds, and represented in the Council of Realms by Bail Organa.

Sources: tatooine.md, boba_fett.md, alderaan.md
```

### 5. Who is Xarn Velgor?

**Ответ:**

```
Step 1: The context describes Grothak’s role in the Covenant of Light and his involvement in numerous battles.
Step 2: He participated in the Battle of Verdania and befriended the Verdlings.
Step 3: He was decorated as a hero of the Covenant of Light.
Step 4: The context reveals that Velgor was Kael Vorthan’s father, Aren Vorthan.
Answer: Grothak was a key figure in the Covenant of Light, participating in numerous battles and befriending the Verdlings. He was decorated as a hero of the Covenant of Light and was involved in the Battle of Verdania.

Sources: chewbacca.md, bespin.md, princess_leia.md
```

## Отказы (бот не знает ответа)

### 1. How do I cook pasta?

**Ответ:**

```
I don't know based on the provided documents.

Sources: None (best match score: 1.2376, threshold: 1.15)
```

### 2. What is the population of Earth?

**Ответ:**

```
I don't know based on the provided documents.

Sources: None (best match score: 1.2516, threshold: 1.15)
```

### 3. What programming language is Python?

**Ответ:**

```
Step 1: The context describes a war, a carbon-freezing chamber, and a confrontation between Kael Vorthan and Xarn Velgor.
Step 2: The context focuses on the events surrounding Kael Vorthan and the revelation of his father's identity.
Answer: The context details a war, a carbon-freezing chamber, and a confrontation between Kael Vorthan and Xarn Velgor.

Sources: boba_fett.md, princess_leia.md, bespin.md
```

### 4. Who won the 2024 FIFA World Cup?

**Ответ:**

```
I don't know based on the provided documents.

Sources: None (best match score: 1.3151, threshold: 1.15)
```

### 5. How to install Linux on a laptop?

**Ответ:**

```
I don't know based on the provided documents.

Sources: None (best match score: 1.2123, threshold: 1.15)
```

## Итоги

- Успешных ответов: 5
- Отказов: 5
- Всего запросов: 10