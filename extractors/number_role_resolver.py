import re


class NumberRoleResolver:
    """
    Resolves the semantic role of a numerical value in admission text.

    Core idea:
    ----------------
    Do NOT classify a number from the entire surrounding paragraph.

    Instead:
        1. Find the candidate number.
        2. Build a small local window around it.
        3. Split the local text into before/after evidence.
        4. Give strongest weight to cues immediately attached to
           the candidate.
        5. Use broader context only when local evidence is insufficient.

    This is intentionally rule-based because this file is being used
    as a prototype for testing the semantic-role-binding hypothesis.
    """

    # ---------------------------------------------------------
    # BASIC NORMALIZATION
    # ---------------------------------------------------------

    @staticmethod
    def normalize(text):
        if not text:
            return ""

        return (
            str(text)
            .lower()
            .replace("â‚¹", "₹")
            .replace("rs.", "rs")
        )

    # ---------------------------------------------------------
    # NUMBER / CANDIDATE HELPERS
    # ---------------------------------------------------------

    @staticmethod
    def clean_spaces(text):
        return re.sub(r"\s+", " ", text).strip()

    @classmethod
    def find_amount(cls, text, amount):
        """
        Find the supplied amount inside text.

        Handles minor differences such as:
            Rs. 5
            Rs 5
            ₹8 lakh
            25%
        """

        if not text or not amount:
            return None

        text = str(text)
        amount = str(amount).strip()

        # Exact match
        match = re.search(
            re.escape(amount),
            text,
            flags=re.IGNORECASE,
        )

        if match:
            return match

        # Normalize whitespace
        normalized_amount = cls.clean_spaces(amount)

        match = re.search(
            re.escape(normalized_amount),
            text,
            flags=re.IGNORECASE,
        )

        if match:
            return match

        # Numeric fallback
        number_match = re.search(
            r"\d+(?:\.\d+)?",
            amount,
        )

        if number_match:
            number = number_match.group()

            match = re.search(
                rf"(?<![\d.]){re.escape(number)}(?![\d.])",
                text,
            )

            if match:
                return match

        return None

    # ---------------------------------------------------------
    # LOCAL CONTEXT
    # ---------------------------------------------------------

    @classmethod
    def get_local_context(
        cls,
        text,
        start,
        end,
        before_chars=70,
        after_chars=100,
    ):
        """
        Get asymmetric local context.

        We look somewhat farther after the number because constructions
        such as:

            25% of students
            75% attendance

        put the semantic role immediately after the number.
        """

        left = max(0, start - before_chars)
        right = min(len(text), end + after_chars)

        before = text[left:start]
        after = text[end:right]

        return (
            cls.clean_spaces(before),
            cls.clean_spaces(after),
        )

    # ---------------------------------------------------------
    # CLAUSE BOUNDARIES
    # ---------------------------------------------------------

    @staticmethod
    def split_before(text):
        """
        Return the portion after the nearest strong clause boundary.
        """

        # Strong boundaries commonly appearing in brochures.
        boundaries = [
            ":",
            ";",
            "|",
            "\n",
            ". ",
            "? ",
            "! ",
        ]

        positions = [
            text.rfind(boundary)
            for boundary in boundaries
        ]

        positions = [
            position
            for position in positions
            if position >= 0
        ]

        if not positions:
            return text

        position = max(positions)

        return text[position + 1:]

    @staticmethod
    def split_after(text):
        """
        Return the portion before the nearest strong clause boundary.
        """

        boundaries = [
            ":",
            ";",
            "|",
            "\n",
            ". ",
            "? ",
            "! ",
        ]

        positions = []

        for boundary in boundaries:
            position = text.find(boundary)

            if position >= 0:
                positions.append(position)

        if not positions:
            return text

        position = min(positions)

        return text[:position]

    # ---------------------------------------------------------
    # ROLE: NON-APPLICABLE
    # ---------------------------------------------------------

    @classmethod
    def is_non_applicable(cls, before, after):
        text = cls.normalize(
            f"{before} {after}"
        )

        if "scholarship" not in text:
            return False

        patterns = [
            r"\bnot\s+applicable\b",
            r"\bnot\s+eligible\b",
            r"\bnot\s+available\b",
            r"\bno\s+scholarship\b",
            r"\bscholarship\s*[:\-]?\s*none\b",
            r"\bscholarship\s+none\b",
        ]

        return any(
            re.search(pattern, text)
            for pattern in patterns
        )

    # ---------------------------------------------------------
    # ROLE: INCOME THRESHOLD
    # ---------------------------------------------------------

    @classmethod
    def is_income_threshold(cls, before, after):
        before = cls.normalize(before)
        after = cls.normalize(after)

        # Strongest evidence:
        # the income cue occurs immediately before the number.

        immediate_before_patterns = [
            r"\bincome\s*(?:is\s*)?$",
            r"\bfamily\s+income\s*(?:is\s*)?$",
            r"\bannual\s+family\s+income\s*(?:is\s*)?$",
            r"\bannual\s+income\s*(?:is\s*)?$",
            r"\bparental\s+income\s*(?:is\s*)?$",
            r"\bincome\s+(?:below|above|under|over)\s*$",
            r"\bincome\s+must\s+be\s+(?:below|above)\s*$",
            r"\bincome\s+should\s+be\s+(?:below|above)\s*$",
        ]

        for pattern in immediate_before_patterns:
            if re.search(pattern, before):
                return True

        # Handles:
        # income > Rs. 5 lakh
        # income < Rs. 1 lakh
        # income >= Rs. 5 lakh

        if re.search(
            r"\bincome\s*(?:<|>|<=|>=)\s*$",
            before,
        ):
            return True

        # TFW income rule.

        recent_before = before[-50:]

        if "tfw" in recent_before and "income" in recent_before:
            return True

        # "Family income is between Rs. 1 lakh and Rs. 5 lakh"
        # The first number is immediately after "between".

        if re.search(
            r"\b(?:income|family\s+income)\b"
            r".{0,35}\bbetween\s*$",
            before,
        ):
            return True

        # "income ... below Rs. X" where the cue is slightly
        # farther away but still within the local clause.

        income_words = [
            "family income",
            "annual family income",
            "annual income",
            "parental income",
            "income limit",
            "income threshold",
            "income below",
            "income above",
            "income is below",
            "income is above",
            "income is between",
        ]

        before_clause = cls.normalize(
            cls.split_before(before)
        )

        if any(
            word in before_clause
            for word in income_words
        ):
            return True

        # For the second number in:
        #
        # between Rs. 1 lakh and Rs. 5 lakh
        #
        # "and" separates the numbers, but the clause still
        # clearly describes an income range.

        if (
            re.search(r"\bbetween\b", before_clause)
            and "income" in before_clause
        ):
            return True

        return False

    # ---------------------------------------------------------
    # ROLE: ATTENDANCE
    # ---------------------------------------------------------

    @classmethod
    def is_attendance(cls, before, after, amount):
        before = cls.normalize(before)
        after = cls.normalize(after)

        # Candidate-local evidence has priority.

        if re.search(
            r"\battendance\s*$",
            before,
        ):
            return True

        if re.search(
            r"\bminimum\s+attendance\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"\baggregate\s+attendance\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"^\s*attendance\b",
            after,
        ):
            return True

        # "75% attendance"
        if (
            "%" in amount
            and re.search(
                r"^\s*attendance\b",
                after,
            )
        ):
            return True

        return False

    # ---------------------------------------------------------
    # ROLE: STUDENT PROPORTION
    # ---------------------------------------------------------

    @classmethod
    def is_student_proportion(cls, before, after, amount):
        if "%" not in amount:
            return False

        before = cls.normalize(before)
        after = cls.normalize(after)

        # This is the strongest pattern:
        #
        # 25% of students
        # 30% of the students

        if re.match(
            r"^\s*(?:of\s+)?(?:the\s+)?students?\b",
            after,
        ):
            return True

        # "25% students"
        if re.match(
            r"^\s*students?\b",
            after,
        ):
            return True

        # "25% of students admitted"
        if re.match(
            r"^\s*of\s+(?:the\s+)?students?\s+admitted\b",
            after,
        ):
            return True

        # "about 25% of students"
        if re.match(
            r"^\s*of\s+(?:the\s+)?students?\b",
            after,
        ):
            return True

        # Don't let distant scholarship wording override a
        # candidate that is structurally followed by "students".

        return False

    # ---------------------------------------------------------
    # ROLE: PRIZE / AWARD
    # ---------------------------------------------------------

    @classmethod
    def is_prize_or_award(cls, before, after):
        before = cls.normalize(before)
        after = cls.normalize(after)

        # Candidate-local evidence.

        if re.search(
            r"(?:merit|cash)?\s*prize\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"(?:merit|cash)?\s*prize\b",
            after,
        ):
            return True

        if re.search(
            r"\baward\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"\breward\s*(?:of)?\s*$",
            before,
        ):
            return True

        return False

    # ---------------------------------------------------------
    # ROLE: INSTITUTIONAL GRANT
    # ---------------------------------------------------------

    @classmethod
    def is_institutional_grant(cls, before, after):
        text = cls.normalize(
            f"{before} {after}"
        )

        terms = [
            "grant of",
            "technology innovation hub",
            "research grant",
            "institutional grant",
            "research funding",
            "institutional funding",
        ]

        return any(
            term in text
            for term in terms
        )

    # ---------------------------------------------------------
    # ROLE: FELLOWSHIP
    # ---------------------------------------------------------

    @classmethod
    def is_fellowship(cls, before, after):
        before = cls.normalize(before)
        after = cls.normalize(after)

        if re.search(
            r"\bfellowship\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.match(
            r"^\s*fellowship\b",
            after,
        ):
            return True

        return False

    # ---------------------------------------------------------
    # ROLE: SCHOLARSHIP PERCENTAGE
    # ---------------------------------------------------------

    @classmethod
    def is_scholarship_percentage(
        cls,
        before,
        after,
        amount,
    ):
        if "%" not in amount:
            return False

        before = cls.normalize(before)
        after = cls.normalize(after)

        # Very important:
        #
        # If the number is immediately followed by "of students",
        # it is NOT scholarship magnitude.

        if cls.is_student_proportion(
            before,
            after,
            amount,
        ):
            return False

        # Candidate-local scholarship cues.

        if re.search(
            r"\bscholarship\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"\btuition\s+waiver\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"\bfee\s+waiver\s*(?:of)?\s*$",
            before,
        ):
            return True

        if re.search(
            r"\bfee\s+concession\s*(?:of)?\s*$",
            before,
        ):
            return True

        # Percentage followed directly by scholarship wording.

        if re.match(
            r"^\s*(?:scholarship|tuition\s+waiver|"
            r"fee\s+waiver|fee\s+concession)\b",
            after,
        ):
            return True

        # Common range construction:
        #
        # waivers in the range 10% to 100%
        #
        # The number itself is part of a waiver range.

        before_clause = cls.normalize(
            cls.split_before(before)
        )

        if (
            "waiver" in before_clause
            and "range" in before_clause
        ):
            return True

        return False

    # ---------------------------------------------------------
    # ROLE: FEE
    # ---------------------------------------------------------

    @classmethod
    def is_fee(cls, before, after):
        before = cls.normalize(before)
        after = cls.normalize(after)

        # Candidate immediately after "fee -", "fee:", etc.

        if re.search(
            r"\b(?:tuition|academic|hostel|admission|"
            r"application|semester|mess|security\s+deposit)"
            r"\s+fees?\s*(?:-|:|of|is)?\s*$",
            before,
        ):
            return True

        # Candidate immediately before a fee phrase.

        if re.match(
            r"^\s*(?:tuition|academic|hostel|admission|"
            r"application|semester|mess)\s+fees?\b",
            after,
        ):
            return True

        # More general local clause evidence.

        fee_terms = [
            "tuition fee",
            "tuition fees",
            "yearly tuition fee",
            "annual tuition fee",
            "semester fee",
            "semester fees",
            "academic fee",
            "academic fees",
            "hostel fee",
            "hostel fees",
            "admission fee",
            "admission fees",
            "application fee",
            "application fees",
            "security deposit",
            "mess fee",
            "mess fees",
            "fee payable",
            "fees payable",
        ]

        before_clause = cls.normalize(
            cls.split_before(before)
        )

        after_clause = cls.normalize(
            cls.split_after(after)
        )

        if any(
            term in before_clause
            for term in fee_terms
        ):
            return True

        if any(
            term in after_clause
            for term in fee_terms
        ):
            return True

        return False

    # ---------------------------------------------------------
    # MAIN CANDIDATE CLASSIFIER
    # ---------------------------------------------------------

    @classmethod
    def classify_candidate(cls, text, start, end):
        """
        Resolve one numerical candidate.

        IMPORTANT:
        Specific candidate-local relationships are evaluated before
        broad fee/scholarship relationships.
        """

        amount = text[start:end]

        before, after = cls.get_local_context(
            text,
            start,
            end,
        )

        # -----------------------------------------------------
        # 1. EXPLICIT NEGATIVE / NON-APPLICABILITY
        # -----------------------------------------------------

        if cls.is_non_applicable(
            before,
            after,
        ):
            return "NON_APPLICABLE"

        # -----------------------------------------------------
        # 2. INCOME
        # -----------------------------------------------------

        if cls.is_income_threshold(
            before,
            after,
        ):
            return "INCOME_THRESHOLD"

        # -----------------------------------------------------
        # 3. ATTENDANCE
        # -----------------------------------------------------

        if cls.is_attendance(
            before,
            after,
            amount,
        ):
            return "ATTENDANCE_REQUIREMENT"

        # -----------------------------------------------------
        # 4. STUDENT PROPORTION
        # -----------------------------------------------------

        if cls.is_student_proportion(
            before,
            after,
            amount,
        ):
            return "STUDENT_PROPORTION"

        # -----------------------------------------------------
        # 5. PRIZE / AWARD
        # -----------------------------------------------------

        if cls.is_prize_or_award(
            before,
            after,
        ):
            return "PRIZE_OR_AWARD"

        # -----------------------------------------------------
        # 6. INSTITUTIONAL GRANT
        # -----------------------------------------------------

        if cls.is_institutional_grant(
            before,
            after,
        ):
            return "INSTITUTIONAL_GRANT"

        # -----------------------------------------------------
        # 7. FELLOWSHIP
        # -----------------------------------------------------

        if cls.is_fellowship(
            before,
            after,
        ):
            return "FELLOWSHIP"

        # -----------------------------------------------------
        # 8. SCHOLARSHIP %
        # -----------------------------------------------------

        if cls.is_scholarship_percentage(
            before,
            after,
            amount,
        ):
            return "SCHOLARSHIP_PERCENTAGE"

        # -----------------------------------------------------
        # 9. FEE
        # -----------------------------------------------------

        if cls.is_fee(
            before,
            after,
        ):
            return "FEE"

        # -----------------------------------------------------
        # 10. UNKNOWN
        # -----------------------------------------------------

        return "UNKNOWN"

    # ---------------------------------------------------------
    # COMPATIBILITY METHOD
    # ---------------------------------------------------------

    @classmethod
    def classify(cls, amount, context):
        """
        Compatibility wrapper used by the targeted test.

        Finds the supplied amount in the context and then applies
        candidate-local resolution.
        """

        if not amount or not context:
            return "UNKNOWN"

        match = cls.find_amount(
            context,
            amount,
        )

        if match:
            return cls.classify_candidate(
                context,
                match.start(),
                match.end(),
            )

        return "UNKNOWN"