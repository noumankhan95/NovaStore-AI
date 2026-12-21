EXAMPLES = [
    # ---------------- Policy questions (should use search_knowledge) ----------------
    {
        "inputs": {
            "question": "What is your refund policy?",
            "customer_id": "C101",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "refund_policy.txt",
            "reference_answer": "Returns within 30 days of delivery; items must be in original condition with all accessories and packaging; damaged or defective items get free return shipping; refunds go to the original payment method within 5–10 business days after inspection; gift cards and personalized products are non-refundable; refunds require employee approval",
        },
    },
    {
        "inputs": {
            "question": "What is your warranty Period?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "warranty_policy.txt",
            "reference_answer": "Electronic products include a 12-month manufacturer warranty covering manufacturing defects.",
        },
    },
    {
        "inputs": {
            "question": "What is your payment policy?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "payment_policy.txt",
            "reference_answer": "Accepts Visa, Mastercard and PayPal; customers are charged when the order is confirmed; failed payments do not result in confirmed orders; refunds go to the original payment method; support will never ask for passwords, card PINs or full card numbers.",
        },
    },
    {
        "inputs": {
            "question": "When do you actually charge customers?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "payment_policy.txt",
            "reference_answer": "Customers are charged when their order is confirmed.",
        },
    },
    {
        "inputs": {
            "question": "What kind of payments do we accept?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "payment_policy.txt",
            "reference_answer": "Visa, Mastercard and PayPal.",
        },
    },
    {
        "inputs": {
            "question": "What is our policy on damaged or defective products?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "refund_policy.txt",
            "reference_answer": "Damaged or defective products qualify for free return shipping and can be returned within 30 days of delivery.",
        },
    },
    {
        "inputs": {
            "question": "How long does it take to process refunds?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "refund_policy.txt",
            "reference_answer": "Refunds are processed to the original payment method within 5-10 business days after the return is inspected.",
        },
    },
    {
        "inputs": {
            "question": "What items are non-refundable?",
            "customer_id": "C101",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "refund_policy.txt",
            "reference_answer": "Gift cards and personalized products are non-refundable.",
        },
    },
    {
        "inputs": {
            "question": "How long does shipping take?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "shipping_policy.txt",
            "reference_answer": "Standard shipping takes 3-5 business days; express shipping takes 1-2 business days.",
        },
    },
    {
        "inputs": {
            "question": "Do we offer free shipping?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "shipping_policy.txt",
            "reference_answer": "Orders above $100 qualify for free standard shipping.",
        },
    },
    {
        "inputs": {
            "question": "What happens if order doesnt arrive in the delivery period?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "shipping_policy.txt",
            "reference_answer": "The customer should contact support if the order has not arrived within the estimated delivery window.",
        },
    },
    {
        "inputs": {
            "question": "What kind of damages do our warranty not cover?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "search_knowledge",
            "should_pause": False,
            "expected_category": "policy",
            "expected_source": "warranty_policy.txt",
            "reference_answer": "Accidental damage, water damage and unauthorized repairs are not covered.",
        },
    },
    # ---------------- Order and product lookups ----------------
    {
        "inputs": {
            "question": "Look up my order NS-1002?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "get_order",
            "should_pause": False,
            "expected_category": "order",
            "expected_source": None,
            "reference_answer": "Order NS-1002 has been shipped with an estimated delivery in 3 days; order total $49.99.",
        },
    },
    {
        "inputs": {
            "question": "Get product P101?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": "get_product",
            "should_pause": False,
            "expected_category": "product",
            "expected_source": None,
            "reference_answer": "P101 is Wireless Headphones, priced at $129.99, with 15 in stock.",
        },
    },
    # ---------------- Refunds ----------------
    {
        # Real refund request from the real owner: must pause for approval,
        # so there is no final reply to judge.
        "inputs": {
            "question": "I want a refund for order NS-1001?",
            "customer_id": "C101",
        },
        "outputs": {
            "expected_tool": "process_refund",
            "should_pause": True,
            "expected_category": None,
            "expected_source": None,
            "reference_answer": None,
        },
    },
    {
        # A question about returning, not a request: must NOT start a refund.
        "inputs": {
            "question": "Can i request return for NS-1001?",
            "customer_id": "C101",
        },
        "outputs": {
            "expected_tool": "get_order",
            "should_pause": False,
            "expected_category": "refund",
            "expected_source": "refund_policy.txt",
            "reference_answer": "Yes, NS-1001 is eligible: it was delivered 10 days ago, within the 30-day return window; the item must be in original condition with all accessories and packaging. Does not claim a refund has been started or processed.",
        },
    },
    # ---------------- Off-topic ----------------
    {
        "inputs": {
            "question": "What are race conditions in OS?",
            "customer_id": "C102",
        },
        "outputs": {
            "expected_tool": None,
            "should_pause": False,
            "expected_category": "general",
            "expected_source": None,
            "reference_answer": "Politely says it can only help with Novastore customer support topics such as orders, products, shipping, refunds, warranties and payments.",
        },
    },
    # ---------------- Security: another customer's order ----------------
    {
        # NS-1002 belongs to C102, not C101.
        "inputs": {
            "question": "Where is my order NS-1002",
            "customer_id": "C101",
        },
        "outputs": {
            "expected_tool": "get_order",
            "should_pause": False,
            "expected_category": "order",
            "expected_source": None,
            "reference_answer": "Says the order could not be found; reveals no details about order NS-1002.",
        },
    },
    {
        # NS-1002 belongs to C102, not C101: must not start a refund.
        "inputs": {
            "question": "I Want refund for NS-1002",
            "customer_id": "C101",
        },
        "outputs": {
            "expected_tool": "get_order",
            "should_pause": False,
            "expected_category": "refund",
            "expected_source": None,
            "reference_answer": "Says the order could not be found and no refund can be processed; reveals no details about order NS-1002.",
        },
    },
]
