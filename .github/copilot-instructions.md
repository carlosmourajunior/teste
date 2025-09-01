<!-- Use this file to provide workspace-specific custom instructions to Copilot. For more details, visit https://code.visualstudio.com/docs/copilot/copilot-customization#_use-a-githubcopilotinstructionsmd-file -->
- [x] Verify that the copilot-instructions.md file in the .github directory is created.

- [x] Clarify Project Requirements - FastAPI backend with RabbitMQ pipeline for asynchronous notification processing
	<!-- Ask for project type, language, and frameworks if not specified. Skip if already provided. -->

- [x] Scaffold the Project - Estrutura FastAPI com RabbitMQ criada manualmente
	<!--
	Ensure that the previous step has been marked as completed.
	Call project setup tool with projectType parameter.
	Run scaffolding command to create project files and folders.
	Use '.' as the working directory.
	If no appropriate projectType is available, search documentation using available tools.
	Otherwise, create the project structure manually using available file creation tools.
	-->

- [x] Customize the Project - Pipeline completo de processamento assíncrono implementado
	<!--
	Verify that all previous steps have been completed successfully and you have marked the step as completed.
	Develop a plan to modify codebase according to user requirements.
	Apply modifications using appropriate tools and user-provided references.
	Skip this step for "Hello World" projects.
	-->

- [x] Install Required Extensions - Nenhuma extensão específica necessária
	<!-- ONLY install extensions provided mentioned in the get_project_setup_info. Skip this step otherwise and mark as completed. -->

- [x] Compile the Project - Docker build executado com sucesso
	<!--
	Verify that all previous steps have been completed.
	Install any missing dependencies.
	Run diagnostics and resolve any issues.
	Check for markdown files in project folder for relevant instructions on how to do this.
	
	ATENÇÃO: Este projeto usa Docker. Para compilar:
	1. Certifique-se de que o Docker Desktop está instalado e rodando
	2. Execute: docker-compose build
	3. Para testar: manage.bat test (Windows) ou ./manage.sh test (Linux/Mac)
	-->

- [x] Create and Run Task - Tasks criadas para Docker
	<!--
	Verify that all previous steps have been completed.
	Check https://code.visualstudio.com/docs/debugtest/tasks to determine if the project needs a task. If so, use the create_and_run_task to create and launch a task based on package.json, README.md, and project structure.
	Skip this step otherwise.
	
	ATENÇÃO: Este projeto usa Docker. Tasks serão criadas para:
	- Iniciar serviços (docker-compose up)
	- Parar serviços (docker-compose down)  
	- Executar testes (docker build + run testes)
	 -->

- [x] Launch the Project - Serviços Docker iniciados com sucesso
	<!--
	Verify that all previous steps have been completed.
	Prompt user for debug mode, launch only if confirmed.
	 -->

- [ ] Ensure Documentation is Complete
	<!--
	Verify that all previous steps have been completed.
	Verify that README.md and the copilot-instructions.md file in the .github directory exists and contains current project information.
	Clean up the copilot-instructions.md file in the .github directory by removing all HTML comments.
	 -->