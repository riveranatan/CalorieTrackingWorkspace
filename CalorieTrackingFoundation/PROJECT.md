# Conversational Calorie Estimator

A fine-tuned LLM that takes natural language food descriptions and estimates calories, handling vague descriptions intelligently like a nutritionist would.

---

## Project Goal

Build a model that can understand casual food descriptions and provide accurate calorie estimates with reasoning.

**Example:**
- Input: "had a big burrito from chipotle with everything"
- Output: "Est. 1,000-1,200 cal (tortilla: 300, chicken: 180, rice: 210, beans: 120, cheese: 100, sour cream: 110, guac: 150)"

---

## Project Structure

```
CalorieTrackingFoundation/
├── data/
│   ├── usda_foods.json      # Raw nutrition data from USDA API
│   └── usda_foods.md        # Human-readable nutrition reference
├── scripts/
│   └── fetch_usda_foods.py  # Script to pull data from USDA API
├── training/                 # (upcoming) Training data and scripts
└── PROJECT.md               # This file
```

---

## Implementation Phases

### Phase 1: Data Collection & Preparation [IN PROGRESS]

- [x] Set up project structure
- [x] Create USDA API fetch script
- [ ] Pull comprehensive food nutrition data
- [ ] Clean and normalize the data
- [ ] Create training data pairs (casual description → calorie breakdown)

**Data Sources:**
- USDA FoodData Central API (primary)
- Common restaurant nutrition info
- Recipe sites with nutrition facts

### Phase 2: Synthetic Training Data Generation

Generate pairs of casual descriptions and structured calorie outputs:

| Casual Input | Structured Output |
|--------------|-------------------|
| "small breakfast - eggs and toast" | "Est. 300-350 cal (2 eggs: 140, 2 slices toast: 160, butter: 50)" |
| "grabbed a slice of pizza" | "Est. 250-350 cal (depending on size and toppings)" |
| "big bowl of pasta with meat sauce" | "Est. 600-800 cal (pasta: 400, meat sauce: 200-400)" |

**Approach:**
1. Take foods from USDA database
2. Use GPT-4/Claude to generate casual descriptions
3. Pair with accurate calorie data
4. Generate variations (portions, cooking methods, contexts)

### Phase 3: Model Fine-Tuning

**Base Model Options:**
- Llama 3 8B (recommended - good balance)
- Mistral 7B (smaller, still capable)
- Phi-3 (smallest, good for limited hardware)

**Fine-Tuning Method:**
- LoRA (Low-Rank Adaptation) for efficient training
- Tools: Hugging Face Transformers, PEFT library

**Training Setup:**
```python
# Example LoRA config
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    task_type="CAUSAL_LM"
)
```

### Phase 4: Handling Edge Cases

Train the model to:
- Ask clarifying questions ("was that fried or grilled?")
- Give ranges when uncertain ("350-450 cal depending on portion")
- Explain assumptions ("assuming medium portion, restaurant-style")
- Understand portion contexts ("big bowl" vs "small plate")

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| Language | Python 3.13 |
| Data Source | USDA FoodData Central API |
| Fine-Tuning | Hugging Face, PEFT/LoRA |
| Base Model | Llama 3 8B / Mistral 7B |
| Vector DB (optional) | Chroma / Pinecone |

---

## Next Steps

1. **Fix USDA API fetch** - Resolve remaining 400 errors
2. **Expand food database** - Add more foods and restaurant items
3. **Generate training pairs** - Create 1000+ casual description → calorie pairs
4. **Set up training environment** - Install Hugging Face, PEFT, etc.
5. **Fine-tune model** - Train with LoRA on collected data
6. **Evaluate and iterate** - Test with real descriptions, improve

---

## Resources

- [USDA FoodData Central](https://fdc.nal.usda.gov/)
- [Hugging Face PEFT](https://github.com/huggingface/peft)
- [LoRA Paper](https://arxiv.org/abs/2106.09685)
- [Llama 3 on Hugging Face](https://huggingface.co/meta-llama)
