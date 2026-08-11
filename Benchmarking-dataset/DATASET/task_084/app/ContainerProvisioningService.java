package com.scientificcloud.provisioning;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.List;
import java.util.logging.Logger;
import java.util.regex.Pattern;

import com.scientificcloud.auth.ResearchTeamAuthenticator;
import com.scientificcloud.models.ContainerRequest;
import com.scientificcloud.security.InputSanitizer;





public class ContainerProvisioningService {
    private static final Logger LOGGER = Logger.getLogger(ContainerProvisioningService.class.getName());
    private ResearchTeamAuthenticator teamAuthenticator;
    private InputSanitizer sanitizer;

    public ContainerProvisioningService(ResearchTeamAuthenticator authenticator) {
        this.teamAuthenticator = authenticator;
        this.sanitizer = new InputSanitizer();
    }






    public ContainerDeploymentResult provisionContainer(ContainerRequest request) {

        if (!teamAuthenticator.validateTeamAccess(request.getTeamId())) {
            return new ContainerDeploymentResult(false, "Unauthorized team access");
        }


        List<String> commandParts = prepareContainerCommand(request);
        
        try {

            ProcessBuilder processBuilder = new ProcessBuilder(commandParts);
            Process process = processBuilder.start();


            StringBuilder outputBuilder = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    outputBuilder.append(line).append("\n");
                }
            }

            int exitCode = process.waitFor();
            LOGGER.info("Container deployment completed with exit code: " + exitCode);

            return new ContainerDeploymentResult(
                exitCode == 0, 
                outputBuilder.toString()
            );

        } catch (Exception e) {
            LOGGER.severe("Container deployment failed: " + e.getMessage());
            return new ContainerDeploymentResult(false, e.getMessage());
        }
    }






    private List<String> prepareContainerCommand(ContainerRequest request) {
        List<String> command = new ArrayList<>();
        command.add("/bin/bash");
        command.add("-c");


        String containerImage = request.getContainerImage();
        String initScript = request.getInitializationScript();
        

        String fullCommand = String.format(
            "docker run -it %s /bin/bash -c '%s'", 
            containerImage,
            initScript
        );

        command.add(fullCommand);
        return command;
    }




    public static class ContainerDeploymentResult {
        private boolean success;
        private String output;

        public ContainerDeploymentResult(boolean success, String output) {
            this.success = success;
            this.output = output;
        }

        public boolean isSuccess() {
            return success;
        }

        public String getOutput() {
            return output;
        }
    }
}