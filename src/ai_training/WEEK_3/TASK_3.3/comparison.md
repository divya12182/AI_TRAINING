# Task 3.3 - LangChain Comparison

## 1. Prompt Template

**Old implementation:**
I created and sent the prompt manually in my LLM code.

**LangChain:**
LangChain uses `ChatPromptTemplate` to create the prompt.

**Was it worth it?**
Yes.

**Why:**
It makes the prompt structure easier to read and change.

---

## 2. Chat Model

**Old implementation:**
I manually handled the LLM API call and configuration.

**LangChain:**
`ChatOpenAI` handles the chat model connection.

**Was it worth it?**
Yes.

**Why:**
It reduces the amount of API connection code I need to write.

---

## 3. Output Parser

**Old implementation:**
I handled the response directly from the model.

**LangChain:**
`StrOutputParser` converts the model response into a normal string.

**Was it worth it?**
Yes.

**Why:**
It gives a simple and consistent output for my application.

---

## 4. Connecting the Steps

**Old implementation:**
I had to manually call each step and handle the flow.

**LangChain:**
LCEL connects the steps using:

```python
chain = prompt | model | parser
```

**Was it worth it?**
Yes.

**Why:**
The complete flow is easier to understand and maintain.

---

## What LangChain Hid From Me

LangChain hides some low-level details such as:

1. Prompt message formatting.
2. Model/API request handling.
3. Response parsing.
4. Connecting the different steps together.

This makes the code shorter and easier to read, but I lose some direct control over the low-level process.

---

## Callback Hook

LangChain provides callback hooks during chain execution.

I will use the callback hook in **Week 6** for:

* Logging
* Token usage
* Response time
* Tracing
* Monitoring

---

## Conclusion

The old implementation gives me more control over the low-level details.

The LangChain implementation is shorter and easier to organize.

For this project, I think LangChain is useful because it makes the prompt, model, parser, and chain flow easier to manage.
