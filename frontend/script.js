
console.log("=================================");
console.log("DevInsight AI Started");
console.log("=================================");


// ======================================================
// CONFIG
// ======================================================

const API_URL = "http://127.0.0.1:8001";


// ======================================================
// DOM ELEMENTS
// ======================================================

const fileInput = document.getElementById("fileInput");
const questionInput = document.getElementById("questionInput");
const analyzeBtn = document.getElementById("analyzeBtn");
const status = document.getElementById("status");
const result = document.getElementById("result");

const selectedFile = document.getElementById("selectedFile");


// Dashboard
const requirementCount =
    document.getElementById("requirementCount");

const issueCount =
    document.getElementById("issueCount");

const conflictCount =
    document.getElementById("conflictCount");

const testCaseCount =
    document.getElementById("testCaseCount");


// Quality score
const overallScore =
    document.getElementById("overallScore");

const scoreBreakdown =
    document.getElementById("scoreBreakdown");


// AI Answer
const answerText =
    document.getElementById("answerText");

const findingsList =
    document.getElementById("findingsList");

const conclusionBox =
    document.getElementById("conclusionBox");

const confidence =
    document.getElementById("confidence");


// Requirements
const requirementsContainer =
    document.getElementById("requirementsContainer");


// Issues
const issuesContainer =
    document.getElementById("issuesContainer");


// Conflicts
const conflictsContainer =
    document.getElementById("conflictsContainer");


// Test cases
const testCasesContainer =
    document.getElementById("testCasesContainer");
    // ======================================================
// PREVENT FORM SUBMISSION / PAGE RELOAD
// ======================================================

const analyzeForm = analyzeBtn
    ? analyzeBtn.closest("form")
    : null;

if (analyzeForm) {

    console.log(
        "Analyze button is inside a form."
    );

    analyzeForm.addEventListener(
        "submit",
        function (event) {

            console.log(
                "FORM SUBMIT BLOCKED"
            );

            event.preventDefault();
            event.stopPropagation();

            analyzeDocument(event);
        }
    );
}


// ======================================================
// DOM CHECK
// ======================================================

console.log("fileInput:", fileInput);
console.log("questionInput:", questionInput);
console.log("analyzeBtn:", analyzeBtn);
console.log("status:", status);
console.log("result:", result);
console.log("selectedFile:", selectedFile);

console.log("requirementCount:", requirementCount);
console.log("issueCount:", issueCount);
console.log("conflictCount:", conflictCount);
console.log("testCaseCount:", testCaseCount);

console.log("overallScore:", overallScore);
console.log("scoreBreakdown:", scoreBreakdown);

console.log("answerText:", answerText);
console.log("findingsList:", findingsList);
console.log("conclusionBox:", conclusionBox);
console.log("confidence:", confidence);

console.log("requirementsContainer:", requirementsContainer);
console.log("issuesContainer:", issuesContainer);
console.log("conflictsContainer:", conflictsContainer);
console.log("testCasesContainer:", testCasesContainer);


// ======================================================
// REQUIRED ELEMENT CHECK
// ======================================================

if (
    !fileInput ||
    !questionInput ||
    !analyzeBtn ||
    !status ||
    !result
) {

    console.error(
        "ERROR: Required HTML element missing."
    );

}
else {

    console.log(
        "All required HTML elements found."
    );

    const analyzeForm =
        analyzeBtn.closest("form");


    if (analyzeForm) {

        console.log(
            "Analyze button is inside a form."
        );


        analyzeForm.addEventListener(
            "submit",
            function (event) {

                console.log(
                    "FORM SUBMIT BLOCKED"
                );

                event.preventDefault();
                event.stopPropagation();

                analyzeDocument(event);
            }
        );

    }
    else {

        analyzeBtn.addEventListener(
            "click",
            analyzeDocument
        );

    }
}


// ======================================================
// FILE SELECTION
// ======================================================

if (fileInput) {

    fileInput.addEventListener(
        "change",
        function () {

            const file =
                fileInput.files[0];

            if (file) {

                console.log(
                    "Selected PDF:",
                    file
                );

                if (selectedFile) {

                    selectedFile.textContent =
                        "Selected: " +
                        file.name;
                }

            }
            else {

                if (selectedFile) {

                    selectedFile.textContent =
                        "No file selected";
                }
            }
        }
    );
}


// ======================================================
// MAIN ANALYSIS FUNCTION
// ======================================================

async function analyzeDocument(event) {

    if (event) {
        event.preventDefault();
    }


    console.log("=================================");
    console.log("BUTTON CLICKED");
    console.log("=================================");


    // ==================================================
    // GET INPUTS
    // ==================================================

    const file =
        fileInput.files[0];

    const question =
        questionInput.value.trim();


    console.log(
        "File:",
        file
    );

    console.log(
        "Question:",
        question
    );


    // ==================================================
    // VALIDATION
    // ==================================================

    if (!file) {

        status.textContent =
            "Please select a PDF.";

        status.className =
            "status error";

        return;
    }


    if (
        file.type !== "application/pdf" &&
        !file.name.toLowerCase().endsWith(".pdf")
    ) {

        status.textContent =
            "Please select a valid PDF file.";

        status.className =
            "status error";

        return;
    }


    if (!question) {

        status.textContent =
            "Please enter a question.";

        status.className =
            "status error";

        return;
    }


    console.log(
        "Validation passed"
    );


    // ==================================================
    // RESET UI
    // ==================================================

    analyzeBtn.disabled = true;

    status.textContent =
        "Uploading document...";

    status.className =
        "status loading";


    clearPreviousResults();


    if (result) {

        result.textContent =
            "Processing document...";
    }


    try {

        // ==================================================
        // STEP 1
        // CREATE FORM DATA
        // ==================================================

        console.log("---------------------------------");
        console.log("STEP 1: Creating FormData");
        console.log("---------------------------------");


        const formData =
            new FormData();


        formData.append(
            "file",
            file
        );


        console.log(
            "FormData created"
        );


        // ==================================================
        // STEP 2
        // UPLOAD PDF
        // ==================================================

        status.textContent =
            "Uploading PDF...";


        console.log("---------------------------------");
        console.log(
            "STEP 2: Sending POST request to /upload"
        );
        console.log("---------------------------------");


        console.log(
            "BEFORE /upload FETCH"
        );


        const uploadResponse =
            await fetch(
                API_URL + "/upload",
                {
                    method: "POST",
                    body: formData
                }
            );


        console.log(
            "AFTER /upload FETCH"
        );


        console.log(
            "Upload HTTP Status:",
            uploadResponse.status
        );


        // ==================================================
        // READ UPLOAD RESPONSE
        // ==================================================

        const uploadText =
            await uploadResponse.text();


        console.log(
            "Upload Raw Response:",
            uploadText
        );


        if (!uploadResponse.ok) {

            throw new Error(
                "Upload failed.\nHTTP " +
                uploadResponse.status +
                "\n\n" +
                uploadText
            );
        }


        let uploadData;


        try {

            uploadData =
                JSON.parse(
                    uploadText
                );

        }
        catch {

            throw new Error(
                "Upload returned invalid JSON.\n\n" +
                uploadText
            );
        }


        console.log(
            "UPLOAD SUCCESS"
        );


        console.log(
            "Upload data:",
            uploadData
        );


        // ==================================================
        // GET DOCUMENT ID
        // ==================================================

        const documentId =
            uploadData.document_id;


        if (!documentId) {

            throw new Error(
                "Backend did not return document_id."
            );
        }


        console.log(
            "Document ID:",
            documentId
        );


        // ==================================================
        // STEP 3
        // ANALYZE
        // ==================================================

        status.textContent =
            "Document uploaded. AI is analyzing...";


        console.log("---------------------------------");
        console.log(
            "STEP 3: Sending POST request to /analyze"
        );
        console.log("---------------------------------");


        const requestBody = {

            document_id:
                documentId,

            question:
                question
        };


        console.log(
            "Analyze request body:",
            requestBody
        );


        console.log(
            "BEFORE /analyze FETCH"
        );


        const analyzeResponse =
            await fetch(
                API_URL + "/analyze",
                {

                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body:
                        JSON.stringify(
                            requestBody
                        )
                }
            );


        console.log(
            "AFTER /analyze FETCH"
        );


        console.log(
            "Analyze HTTP Status:",
            analyzeResponse.status
        );


        // ==================================================
        // READ ANALYSIS RESPONSE
        // ==================================================

        const analyzeText =
            await analyzeResponse.text();


        console.log(
            "Analyze Raw Response:",
            analyzeText
        );


        if (!analyzeResponse.ok) {

            throw new Error(
                "Analysis failed.\nHTTP " +
                analyzeResponse.status +
                "\n\n" +
                analyzeText
            );
        }


        // ==================================================
        // PARSE JSON
        // ==================================================

        let data;


        try {

            data =
                JSON.parse(
                    analyzeText
                );

        }
        catch {

            throw new Error(
                "Backend did not return valid JSON.\n\n" +
                analyzeText
            );
        }


        // ==================================================
        // SUCCESS
        // ==================================================

        console.log("---------------------------------");
        console.log("ANALYSIS SUCCESS");
        console.log("---------------------------------");


        console.log(
            "Final backend data:",
            data
        );


        status.textContent =
            "Analysis completed successfully.";

        status.className =
            "status success";


        // ==================================================
        // DEBUG BACKEND RESPONSE
        // ==================================================

        console.log("=================================");
        console.log("FINAL DATA RECEIVED FROM BACKEND");
        console.log("=================================");

        console.log(
            "Complete data:",
            data
        );

        console.log(
            "answer:",
            data.answer
        );

        console.log(
            "requirements:",
            data.requirements
        );

        console.log(
            "analysis:",
            data.analysis
        );

        console.log(
            "conflicts:",
            data.conflicts
        );

        console.log(
            "test_cases:",
            data.test_cases
        );


        // ==================================================
        // DISPLAY EVERYTHING
        // ==================================================

        try {

            console.log(
                "================================="
            );

            console.log(
                "STARTING UI RENDER"
            );

            console.log(
                "================================="
            );


            displayAnalysis(data);


            console.log(
                "================================="
            );

            console.log(
                "UI RENDER COMPLETED"
            );

            console.log(
                "================================="
            );

        }
        catch (renderError) {

            console.error(
                "================================="
            );

            console.error(
                "UI RENDER ERROR"
            );

            console.error(
                "================================="
            );

            console.error(
                renderError
            );


            if (result) {

                result.textContent =
                    "Backend response received, " +
                    "but UI rendering failed.\n\n" +
                    renderError.message;
            }


            status.textContent =
                "Backend working, UI rendering failed.";

            status.className =
                "status error";
        }


    }
    catch (error) {

        console.error("---------------------------------");
        console.error("FRONTEND ERROR");
        console.error("---------------------------------");

        console.error(
            error
        );


        status.textContent =
            "Error: " +
            error.message;

        status.className =
            "status error";


        if (result) {

            result.textContent =
                "Something went wrong.\n\n" +
                error.message;
        }
    }


    finally {

        analyzeBtn.disabled =
            false;
    }
}


// ======================================================
// CLEAR PREVIOUS RESULTS
// ======================================================

function clearPreviousResults() {

    if (answerText) {

        answerText.textContent =
            "Waiting for analysis...";
    }


    if (findingsList) {

        findingsList.innerHTML =
            "";
    }


    if (conclusionBox) {

        conclusionBox.innerHTML =
            "";
    }


    if (confidence) {

        confidence.textContent =
            "";
    }


    if (requirementsContainer) {

        requirementsContainer.innerHTML =
            `
            <div class="empty-state">
                No requirements analyzed yet.
            </div>
            `;
    }


    if (issuesContainer) {

        issuesContainer.innerHTML =
            `
            <div class="empty-state">
                No issues analyzed yet.
            </div>
            `;
    }


    if (conflictsContainer) {

        conflictsContainer.innerHTML =
            `
            <div class="empty-state">
                No conflicts detected.
            </div>
            `;
    }


    if (testCasesContainer) {

        testCasesContainer.innerHTML =
            `
            <div class="empty-state">
                No test cases generated yet.
            </div>
            `;
    }


    if (requirementCount) {
        requirementCount.textContent = "-";
    }

    if (issueCount) {
        issueCount.textContent = "-";
    }

    if (conflictCount) {
        conflictCount.textContent = "-";
    }

    if (testCaseCount) {
        testCaseCount.textContent = "-";
    }


    if (overallScore) {
        overallScore.textContent = "-";
    }


    if (scoreBreakdown) {
        scoreBreakdown.innerHTML = "";
    }
}


// ======================================================
// DISPLAY ANALYSIS
// ======================================================

function displayAnalysis(data) {

    console.log(
        "Displaying analysis on website..."
    );


    // ==================================================
    // VERIFY DATA
    // ==================================================

    if (!data || typeof data !== "object") {

        throw new Error(
            "Invalid analysis data received from backend."
        );
    }


    console.log(
        "displayAnalysis received:",
        data
    );


    // ==================================================
    // ANSWER
    // ==================================================

    displayAnswer(
        data.answer
    );


    // ==================================================
    // REQUIREMENTS
    // ==================================================

    displayRequirements(
        data.requirements
    );


    // ==================================================
    // ISSUES
    // ==================================================

    displayIssues(
        data.analysis
    );


    // ==================================================
    // QUALITY SCORE
    // ==================================================

    displayQualityScore(
        data.analysis
    );


    // ==================================================
    // CONFLICTS
    // ==================================================

    displayConflicts(
        data.conflicts
    );


    // ==================================================
    // TEST CASES
    // ==================================================

    displayTestCases(
        data.test_cases
    );


    // ==================================================
    // DASHBOARD COUNTS
    // ==================================================

    updateDashboardCounts(
        data
    );


    // ==================================================
    // RAW RESPONSE
    // ==================================================

    if (result) {

        result.textContent =
            JSON.stringify(
                data,
                null,
                2
            );
    }


    console.log(
        "Website updated successfully."
    );
}


// ======================================================
// DISPLAY AI ANSWER
// ======================================================

function displayAnswer(answer) {

    console.log(
        "Displaying AI answer:",
        answer
    );


    if (!answer) {

        console.warn(
            "No answer object received."
        );

        return;
    }


    // --------------------------------------------------
    // Answer text
    // --------------------------------------------------

    if (answerText) {

        if (
            typeof answer === "object" &&
            answer.answer
        ) {

            answerText.textContent =
                answer.answer;

        }
        else {

            answerText.textContent =
                String(answer);
        }
    }


    // --------------------------------------------------
    // Findings
    // --------------------------------------------------

    if (findingsList) {

        findingsList.innerHTML = "";

        if (
            Array.isArray(answer.findings)
        ) {

            answer.findings.forEach(
                function (finding) {

                    const li =
                        document.createElement("li");


                    if (
                        typeof finding === "object" &&
                        finding !== null
                    ) {

                        li.textContent =
                            finding.evidence ||
                            finding.finding ||
                            JSON.stringify(finding);

                    }
                    else {

                        li.textContent =
                            String(finding);
                    }


                    findingsList.appendChild(
                        li
                    );
                }
            );
        }
    }


    // --------------------------------------------------
    // Evidence
    // --------------------------------------------------

    if (
        answer.evidence &&
        Array.isArray(answer.evidence)
    ) {

        console.log(
            "Evidence:",
            answer.evidence
        );
    }


    // --------------------------------------------------
    // Conclusion
    // --------------------------------------------------

    if (
        conclusionBox &&
        answer.conclusion
    ) {

        conclusionBox.innerHTML =
            `
            <strong>Conclusion</strong>
            <p>
                ${escapeHTML(
                    answer.conclusion
                )}
            </p>
            `;
    }


    // --------------------------------------------------
    // Confidence
    // --------------------------------------------------

    if (
        confidence &&
        answer.confidence
    ) {

        confidence.textContent =
            "Confidence: " +
            answer.confidence;
    }
}


// ======================================================
// DISPLAY REQUIREMENTS
// ======================================================

function displayRequirements(requirements) {

    console.log(
        "Displaying requirements:",
        requirements
    );


    if (!requirementsContainer) {
        return;
    }


    requirementsContainer.innerHTML =
        "";


    if (
        !Array.isArray(requirements) ||
        requirements.length === 0
    ) {

        requirementsContainer.innerHTML =
            `
            <div class="empty-state">
                No requirements found.
            </div>
            `;

        return;
    }


    requirements.forEach(
        function (requirement) {

            const card =
                document.createElement("div");

            card.className =
                "requirement-card";


            const header =
                document.createElement("div");

            header.className =
                "requirement-header";


            const id =
                document.createElement("span");

            id.className =
                "requirement-id";

            id.textContent =
                requirement.requirement_id ||
                "N/A";


            const category =
                document.createElement("span");

            category.className =
                "category-badge";

            category.textContent =
                requirement.category ||
                "Uncategorized";


            header.appendChild(id);
            header.appendChild(category);


            const text =
                document.createElement("p");

            text.className =
                "requirement-text";

            text.textContent =
                requirement.requirement ||
                "No requirement text available.";


            card.appendChild(header);
            card.appendChild(text);


            requirementsContainer.appendChild(
                card
            );
        }
    );
}


// ======================================================
// DISPLAY ISSUES
// ======================================================

function displayIssues(analysis) {

    console.log(
        "Displaying issues:",
        analysis
    );


    if (!issuesContainer) {
        return;
    }


    issuesContainer.innerHTML =
        "";


    if (
        !analysis ||
        !Array.isArray(analysis.issues) ||
        analysis.issues.length === 0
    ) {

        issuesContainer.innerHTML =
            `
            <div class="empty-state">
                No issues detected.
            </div>
            `;

        return;
    }


    analysis.issues.forEach(
        function (issue, index) {

            const card =
                document.createElement("div");

            card.className =
                "issue-card";


            const top =
                document.createElement("div");

            top.className =
                "issue-top";


            const titleContainer =
                document.createElement("div");


            const number =
                document.createElement("div");

            number.className =
                "issue-number";

            number.textContent =
                "ISSUE " +
                (index + 1);


            const title =
                document.createElement("h3");

            title.className =
                "issue-title";

            title.textContent =
                issue.issue ||
                "Requirement issue";


            titleContainer.appendChild(
                number
            );

            titleContainer.appendChild(
                title
            );


            const severity =
                document.createElement("span");

            severity.className =
                "severity " +
                String(
                    issue.severity ||
                    "medium"
                ).toLowerCase();

            severity.textContent =
                issue.severity ||
                "Medium";


            top.appendChild(
                titleContainer
            );

            top.appendChild(
                severity
            );


            card.appendChild(
                top
            );


            // Evidence
            appendIssueBlock(
                card,
                "Evidence",
                issue.evidence
            );


            // Explanation
            appendIssueBlock(
                card,
                "Explanation",
                issue.explanation
            );


            // Recommendation
            const recommendation =
                document.createElement("div");

            recommendation.className =
                "issue-block recommendation-box";


            const recommendationTitle =
                document.createElement("strong");

            recommendationTitle.textContent =
                "Recommendation";


            const recommendationText =
                document.createElement("p");

            recommendationText.textContent =
                issue.recommendation ||
                "No recommendation provided.";


            recommendation.appendChild(
                recommendationTitle
            );

            recommendation.appendChild(
                recommendationText
            );


            card.appendChild(
                recommendation
            );


            issuesContainer.appendChild(
                card
            );
        }
    );
}


// ======================================================
// ISSUE BLOCK HELPER
// ======================================================

function appendIssueBlock(
    parent,
    title,
    text
) {

    if (!text) {
        return;
    }


    const block =
        document.createElement("div");

    block.className =
        "issue-block";


    const heading =
        document.createElement("strong");

    heading.textContent =
        title;


    const paragraph =
        document.createElement("p");

    paragraph.textContent =
        text;


    block.appendChild(
        heading
    );

    block.appendChild(
        paragraph
    );


    parent.appendChild(
        block
    );
}


// ======================================================
// DISPLAY QUALITY SCORE
// ======================================================

function displayQualityScore(analysis) {

    console.log(
        "Displaying quality score:",
        analysis
    );


    if (
        !analysis ||
        !analysis.quality_score
    ) {

        console.warn(
            "No quality score received."
        );

        return;
    }


    const score =
        analysis.quality_score;


    // --------------------------------------------------
    // Overall score
    // --------------------------------------------------

    if (overallScore) {

        overallScore.textContent =
            score.overall_score ??
            "-";
    }


    // --------------------------------------------------
    // Score breakdown
    // --------------------------------------------------

    if (!scoreBreakdown) {
        return;
    }


    scoreBreakdown.innerHTML =
        "";


    const scoreItems = [

        {
            name: "Ambiguity",
            value: score.ambiguity_score
        },

        {
            name: "Completeness",
            value: score.completeness_score
        },

        {
            name: "Testability",
            value: score.testability_score
        },

        {
            name: "Security",
            value: score.security_score
        },

        {
            name: "Clarity",
            value: score.clarity_score
        }

    ];


    scoreItems.forEach(
        function (item) {

            const div =
                document.createElement("div");

            div.className =
                "score-item";


            const label =
                document.createElement("span");

            label.textContent =
                item.name;


            const value =
                document.createElement("strong");

            value.textContent =
                item.value ??
                "-";


            div.appendChild(
                label
            );

            div.appendChild(
                value
            );


            scoreBreakdown.appendChild(
                div
            );
        }
    );
}


// ======================================================
// DISPLAY CONFLICTS
// ======================================================

function displayConflicts(conflicts) {

    console.log(
        "Displaying conflicts:",
        conflicts
    );


    if (!conflictsContainer) {
        return;
    }


    conflictsContainer.innerHTML =
        "";


    if (
        !Array.isArray(conflicts) ||
        conflicts.length === 0
    ) {

        conflictsContainer.innerHTML =
            `
            <div class="empty-state">
                No conflicts detected.
            </div>
            `;

        return;
    }


    conflicts.forEach(
        function (conflict, index) {

            const card =
                document.createElement("div");

            card.className =
                "conflict-card";


            const label =
                document.createElement("div");

            label.className =
                "conflict-label";

            label.textContent =
                "CONFLICT " +
                (index + 1);


            card.appendChild(
                label
            );


            if (
                typeof conflict === "string"
            ) {

                const text =
                    document.createElement("p");

                text.className =
                    "conflict-text";

                text.textContent =
                    conflict;

                card.appendChild(
                    text
                );

            }
            else {

                const text =
                    document.createElement("p");

                text.className =
                    "conflict-text";

                text.textContent =
                    JSON.stringify(
                        conflict,
                        null,
                        2
                    );

                card.appendChild(
                    text
                );
            }


            conflictsContainer.appendChild(
                card
            );
        }
    );
}


// ======================================================
// DISPLAY TEST CASES
// ======================================================

function displayTestCases(testCases) {

    console.log(
        "Displaying test cases:",
        testCases
    );


    if (!testCasesContainer) {
        return;
    }


    testCasesContainer.innerHTML =
        "";


    if (
        !Array.isArray(testCases) ||
        testCases.length === 0
    ) {

        testCasesContainer.innerHTML =
            `
            <div class="empty-state">
                No test cases generated.
            </div>
            `;

        return;
    }


    testCases.forEach(
        function (testCase) {

            const card =
                document.createElement("div");

            card.className =
                "test-case-card";


            // --------------------------------------------------
            // Header
            // --------------------------------------------------

            const header =
                document.createElement("div");

            header.className =
                "test-case-header";


            const id =
                document.createElement("span");

            id.className =
                "test-case-id";

            id.textContent =
                testCase.test_case_id ||
                "TEST CASE";


            const priority =
                document.createElement("span");

            priority.className =
                "priority " +
                String(
                    testCase.priority ||
                    "medium"
                ).toLowerCase();

            priority.textContent =
                testCase.priority ||
                "Medium";


            header.appendChild(id);
            header.appendChild(priority);


            card.appendChild(
                header
            );


            // --------------------------------------------------
            // Description
            // --------------------------------------------------

            appendTestBlock(
                card,
                "Description",
                testCase.test_description
            );


            // --------------------------------------------------
            // Preconditions
            // --------------------------------------------------

            appendTestBlock(
                card,
                "Preconditions",
                testCase.preconditions
            );


            // --------------------------------------------------
            // Steps
            // --------------------------------------------------

            if (
                Array.isArray(
                    testCase.test_steps
                )
            ) {

                const block =
                    document.createElement("div");

                block.className =
                    "test-case-block";


                const heading =
                    document.createElement("strong");

                heading.textContent =
                    "Test Steps";


                const list =
                    document.createElement("ol");

                list.className =
                    "test-steps";


                testCase.test_steps.forEach(
                    function (step) {

                        const li =
                            document.createElement("li");

                        li.textContent =
                            step;

                        list.appendChild(
                            li
                        );
                    }
                );


                block.appendChild(
                    heading
                );

                block.appendChild(
                    list
                );


                card.appendChild(
                    block
                );
            }


            // --------------------------------------------------
            // Expected Result
            // --------------------------------------------------

            appendTestBlock(
                card,
                "Expected Result",
                testCase.expected_result
            );


            testCasesContainer.appendChild(
                card
            );
        }
    );
}


// ======================================================
// TEST CASE BLOCK HELPER
// ======================================================

function appendTestBlock(
    parent,
    title,
    text
) {

    if (!text) {
        return;
    }


    const block =
        document.createElement("div");

    block.className =
        "test-case-block";


    const heading =
        document.createElement("strong");

    heading.textContent =
        title;


    const paragraph =
        document.createElement("p");

    paragraph.textContent =
        text;


    block.appendChild(
        heading
    );

    block.appendChild(
        paragraph
    );


    parent.appendChild(
        block
    );
}


// ======================================================
// UPDATE DASHBOARD COUNTS
// ======================================================

function updateDashboardCounts(data) {

    console.log(
        "Updating dashboard counts..."
    );


    if (requirementCount) {

        requirementCount.textContent =
            Array.isArray(data.requirements)
                ? data.requirements.length
                : 0;
    }


    if (issueCount) {

        issueCount.textContent =
            data.analysis &&
            Array.isArray(
                data.analysis.issues
            )
                ? data.analysis.issues.length
                : 0;
    }


    if (conflictCount) {

        conflictCount.textContent =
            Array.isArray(data.conflicts)
                ? data.conflicts.length
                : 0;
    }


    if (testCaseCount) {

        testCaseCount.textContent =
            Array.isArray(data.test_cases)
                ? data.test_cases.length
                : 0;
    }
}


// ======================================================
// ESCAPE HTML
// ======================================================

function escapeHTML(value) {

    if (
        value === null ||
        value === undefined
    ) {

        return "";
    }


    return String(value)
        .replace(
            /&/g,
            "&amp;"
        )
        .replace(
            /</g,
            "&lt;"
        )
        .replace(
            />/g,
            "&gt;"
        )
        .replace(
            /"/g,
            "&quot;"
        )
        .replace(
            /'/g,
            "&#039;"
        );
}


console.log(
    "================================="
);

console.log(
    "DevInsight AI JavaScript Loaded"
);

console.log(
    "================================="
);
