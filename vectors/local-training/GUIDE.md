# A local training method you can carry forward

[First run](README.md) · [Blank card](RUN-CARD.md) · [Example plan](radio-plan.json)

## Ask one question someone can check

“Can this writer beat a model that knows only how often each letter occurs?” is narrow enough to test. “Can it write well?” also needs a reader. Decide which kind of answer you owe before opening a test set.

For the radio example we freeze the question, the learner source and data digests, the settings and the rule for choosing an epoch. The [run card](RUN-CARD.md) carries the human context, including decisions that code cannot infer. The two records can travel separately. Keep a trusted comparison copy of the plan outside the answering process.

## Make the smallest useful model

[The trainer](train.py) is a feed-forward character language model. Five previous character IDs predict the next character. Each position has its own table of 24-number vectors. Look up five rows, add them with a bias and apply the hyperbolic tangent. A second layer converts those 24 activations to one score per possible next character. Softmax turns the scores into probabilities.

The supplied alphabet has 21 characters plus the boundary symbol. There are 5 × 22 × 24 input weights, 24 hidden biases, 22 × 24 output weights and 22 output biases. That makes **3,214 learned values**. Each training position gets one gradient update using the error in the next-character prediction. The trainer starts from seeded random weights and zero biases. You can inspect every operation with a text editor.

A boundary fills the empty context at the start of each message and is the final target. It is never an ordinary character in the corpus. No context crosses messages. The model can stop early by predicting the boundary. Otherwise sampling stops after 120 new characters. It has no conversation history outside the supplied prompt.

## Decide what may enter

Use material you created or have permission to use for this purpose. Keep the source record, allowable use and retention decision separate from the training text. A file being accessible is weak evidence of any of those things.

For a dialogue collection, distinguish who spoke, what was quoted, which version was visible, and what was private. Choose explicitly whether the model should learn both sides, one speaker’s writing or a response conditional on a prompt. These are different experiments. If attribution is unclear, leave the passage out. Do not glue text together across an exclusion. Keep counts by reason without putting private lines into logs.

Separate whole documents, conversations, translations and duplicate families **before** splitting. In the toy corpus, a station is a group. Two messages from that station must stay together. A single template generates much of the language, so even separate stations share a strong pattern. The four test messages cover two held-out stations.

The loader rejects a repeated normalized text anywhere and a family label that crosses splits. It checks compatibility of held-out characters with the training alphabet. It cannot discover every paraphrase or decide whether two rows with different labels share an origin. Preserve any earlier examples that influenced an ancestor as regression controls. Hold back new families for new generalization claims.

## Measure at the right time

- **Training** changes weights. The toy uses one row at a time in seeded shuffled order.
- **Development** chooses among versions. The example saves the earliest minimum development score.
- **Final test** measures the already selected model. Record the result even if it loses.
- **Later investigation** explains a surprise or proposes a correction. The cases you inspected are now familiar.

The example reads the input file to check its structure and fingerprint, including the visible test partition. It postpones scoring test predictions until a model is selected. For a genuinely blind evaluation, have someone else withhold the examples and labels from the trainer until the selection is locked. Record how the independent reader got the evidence.

For character prediction, add up negative base-two log probabilities of the correct targets. Include the end target for each message. Divide by the total number of text characters, excluding those extra markers. A model that predicts the text more accurately on average uses fewer bits per character. The comparator counts training targets, adds one to every count, and predicts the resulting frequencies at every position. It sees the same alphabet.

The example result does not prove that the writer understands a radio, that it can handle a new language, or that the selected model was trained as claimed. A better reading test would compare equally fluent examples from unfamiliar settings, with their origins hidden from the readers.

## Keep a way back

Leave each important run in its own directory. Keep the selected weights and the last recoverable state separate. The example uses ordinary SGD without momentum. The seed and epoch recreate the order, so a partial epoch can restart from the last full one. If you use an optimizer with memory, store its state too. For recurrent models keep the stream position and hidden state, or resume at a clean document boundary. Test a deliberate interruption before a costly run.

For a later experiment, make three comparisons on the same inputs.

1. Can an untouched earlier model reproduce its saved output?
2. Can the new model reproduce that behavior in a declared compatibility mode?
3. What does the new model do when left free?

A stored output alone answers none of those questions. Keep separate records of exact bytes, generated decisions and a reader’s judgment. On two compatible machines we measured the same four-decimal scores with different model-file digests. The files include a Python version field. Even identical computations can produce different records.

## Challenge a shortcut

For a model that reads requests, try a fictional desk with a lamp and a fan. “Turn on the lamp. Leave the fan off.” Reverse the sentences. The two settings should stay the same. Now change only the fan instruction. The lamp should still be on.

Include both on, both off and missing instructions. Otherwise a model can look brilliant just by treating the two settings as opposites. Count wrong actions and missed requests separately. Keep predictions separate from the person’s permission to act. A toy test can run without connecting any device.

## What to keep private

A trusted local pin can detect changed plan bytes. The checker can detect ordinary damage to a model, selection or result. Someone who can rewrite all local records together could still produce a consistent story. Even a signed plan cannot prove that somebody followed it. Independent reproduction and an honest explanation of shared inputs still matter.

The program expects your own small, trusted local files and one process per output folder. It cannot police access, encrypt stored material, prevent copying, redact data, or prevent somebody from running a separate evaluation. Inspect samples for rare phrases and possible disclosures before sharing anything. A matching passage can be commonplace. A missing match cannot rule out memorization.

Keep unreviewed data, models, sample logs, reversible identifiers and private keys out of version control. A useful public account can often consist of a question, an invented example, group counts, the comparison procedure, an observed loss and an open problem.
