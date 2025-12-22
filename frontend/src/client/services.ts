import type { CancelablePromise } from "./core/CancelablePromise";
import { OpenAPI } from "./core/OpenAPI";
import { request as __request } from "./core/request";

import type {
  Body_Login_login_access_token,
  Token,
  UserPublic,
  Message,
  UpdatePassword,
  UserCreate,
  UserRegister,
  UsersPublic,
  UserUpdate,
  UserUpdateMe,
  ChatRequest,
  NewsItem,
  NewsListResponse,
  NewsSummary,
  Body_Fan_Poll_create_poll,
  OptionVoterListResponse,
  PollDetailResponse,
  PollItem,
  PollListResponse,
  PollOptionItem,
  PollResultsResponse,
  PollVoteResponse,
  PollVoterListResponse,
  SeasonItem,
  SeasonListResponse,
  DriverListResponse,
  RallyItem,
  RallyListResponse,
  StageListResponseWithRally,
  CarListResponse,
  DriverItem,
  DriverRallyResponse,
  DriverSeasonResponse,
  DriverStageResponse,
  CarItem,
  StageWithCarsListResponse,
  StageTelemetryResponse,
  TelemetryDataPoint,
  TelemetryItems,
  StageBase,
  StageItem,
  StageListResponse,
} from "./models";

export type LoginData = {
  LoginAccessToken: {
    formData: Body_Login_login_access_token;
  };
};

export type UsersData = {
  ReadUsers: {
    limit?: number;
    skip?: number;
  };
  CreateUser: {
    requestBody: UserCreate;
  };
  UpdateUserMe: {
    requestBody: UserUpdateMe;
  };
  UpdatePasswordMe: {
    requestBody: UpdatePassword;
  };
  RegisterUser: {
    requestBody: UserRegister;
  };
  ReadUserById: {
    userId: string;
  };
  UpdateUser: {
    requestBody: UserUpdate;
    userId: string;
  };
  DeleteUser: {
    userId: string;
  };
};

export type RallyCoachData = {
  ChatWithAgent: {
    requestBody: ChatRequest;
  };
};

export type NewsData = {
  GetNews: {
    endDate?: string | null;
    startDate?: string | null;
  };
  GetNewsById: {
    newsId: string;
  };
};

export type FanPollData = {
  CreatePoll: {
    requestBody: Body_Fan_Poll_create_poll;
  };
  GetPoll: {
    pollId: string;
  };
  DeletePoll: {
    pollId: string;
  };
  GetPollOptions: {
    pollId: string;
  };
  VotePoll: {
    optionId: string;
    pollId: string;
    userId: string;
  };
  GetPollResults: {
    pollId: string;
  };
  GetPollVoters: {
    pollId: string;
  };
  GetOptionVoters: {
    optionId: string;
    pollId: string;
  };
};

export type SeasonsData = {
  GetSeasonById: {
    seasonId: string;
  };
};

export type RalliesData = {
  GetRally: {
    endDate?: string | null;
    startDate?: string | null;
  };
  GetRallyById: {
    rallyId: string;
  };
  GetRalliesBySeason: {
    seasonId: string;
  };
  GetStagesForRally: {
    rallyId: string;
  };
  GetDriversForRally: {
    rallyId: string;
  };
};

export type DriversData = {
  GetDriverById: {
    driverId: string;
  };
  GetCarsForDriver: {
    driverId: string;
  };
  GetDriversByRally: {
    rallyId: string;
  };
  GetDriverAnalysis: {
    /**
     * Driver ID
     */
    driverId: string;
  };
  GetDriverRallyAnalysis: {
    /**
     * Driver ID
     */
    driverId: string;
    /**
     * Rally ID
     */
    rallyId: string;
  };
  GetDriverStageAnalysis: {
    /**
     * Driver ID
     */
    driverId: string;
    /**
     * Stage ID
     */
    stageId: string;
  };
};

export type CarsData = {
  GetCarById: {
    carId: string;
  };
  GetCarsInRally: {
    rallyId: string;
  };
  GetCarsPerStageInRally: {
    rallyId: string;
  };
  GetCarsByDriver: {
    driverId: string;
  };
};

export type TelemetryData = {
  GetTelemetryById: {
    limit?: number | null;
    maxPoints?: number;
    telemetryId: string;
  };
  GetTelemetryByStageAndDriver: {
    driverId: string;
    limit?: number | null;
    maxPoints?: number;
    stageId: string;
  };
  GetTelemetriesByStage: {
    maxPoints?: number;
    stageId: string;
  };
};

export type StagesData = {
  GetStageById: {
    stageId: string;
  };
  GetStagesByRally: {
    rallyId: string;
  };
  GetDriversInStage: {
    stageId: string;
  };
  GetCarsInStage: {
    stageId: string;
  };
};

export class LoginService {
  /**
   * Login Access Token
   * OAuth2 compatible token login, get an access token for future requests
   * @returns Token Successful Response
   * @throws ApiError
   */
  public static loginAccessToken(
    data: LoginData["LoginAccessToken"],
  ): CancelablePromise<Token> {
    const { formData } = data;
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/login/access-token",
      formData: formData,
      mediaType: "application/x-www-form-urlencoded",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Test Token
   * Test access token
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static testToken(): CancelablePromise<UserPublic> {
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/login/test-token",
    });
  }
}

export class UsersService {
  /**
   * Read Users
   * Retrieve users
   * @returns UsersPublic Successful Response
   * @throws ApiError
   */
  public static readUsers(
    data: UsersData["ReadUsers"] = {},
  ): CancelablePromise<UsersPublic> {
    const { skip = 0, limit = 100 } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/users/",
      query: {
        skip,
        limit,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Create User
   * Create new user.
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static createUser(
    data: UsersData["CreateUser"],
  ): CancelablePromise<UserPublic> {
    const { requestBody } = data;
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/users/",
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Read User Me
   * Get current user.
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static readUserMe(): CancelablePromise<UserPublic> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/users/me",
    });
  }

  /**
   * Delete User Me
   * Delete own user.
   * @returns Message Successful Response
   * @throws ApiError
   */
  public static deleteUserMe(): CancelablePromise<Message> {
    return __request(OpenAPI, {
      method: "DELETE",
      url: "/api/v1/users/me",
    });
  }

  /**
   * @deprecated
   * Update User Me
   * Update own user.
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static updateUserMe(
    data: UsersData["UpdateUserMe"],
  ): CancelablePromise<UserPublic> {
    const { requestBody } = data;
    return __request(OpenAPI, {
      method: "PATCH",
      url: "/api/v1/users/me",
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * @deprecated
   * Update Password Me
   * Update own password.
   * @returns Message Successful Response
   * @throws ApiError
   */
  public static updatePasswordMe(
    data: UsersData["UpdatePasswordMe"],
  ): CancelablePromise<Message> {
    const { requestBody } = data;
    return __request(OpenAPI, {
      method: "PATCH",
      url: "/api/v1/users/me/password",
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Register User
   * Create new user without the need to be logged in.
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static registerUser(
    data: UsersData["RegisterUser"],
  ): CancelablePromise<UserPublic> {
    const { requestBody } = data;
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/users/signup",
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Read User By Id
   * Get a specific user by id
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static readUserById(
    data: UsersData["ReadUserById"],
  ): CancelablePromise<UserPublic> {
    const { userId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/users/{user_id}",
      path: {
        user_id: userId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * @deprecated
   * Update User
   * Update a user (admin).
   * @returns UserPublic Successful Response
   * @throws ApiError
   */
  public static updateUser(
    data: UsersData["UpdateUser"],
  ): CancelablePromise<UserPublic> {
    const { userId, requestBody } = data;
    return __request(OpenAPI, {
      method: "PATCH",
      url: "/api/v1/users/{user_id}",
      path: {
        user_id: userId,
      },
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Delete User
   * Delete a user (admin only).
   * @returns Message Successful Response
   * @throws ApiError
   */
  public static deleteUser(
    data: UsersData["DeleteUser"],
  ): CancelablePromise<Message> {
    const { userId } = data;
    return __request(OpenAPI, {
      method: "DELETE",
      url: "/api/v1/users/{user_id}",
      path: {
        user_id: userId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class RallyCoachService {
  /**
   * Chat With Agent
   * @returns any Successful Response
   * @throws ApiError
   */
  public static chatWithAgent(
    data: RallyCoachData["ChatWithAgent"],
  ): CancelablePromise<any> {
    const { requestBody } = data;
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/agent-builder/chat",
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class NewsService {
  /**
   * Get News
   * @returns NewsListResponse Successful Response
   * @throws ApiError
   */
  public static getNews(
    data: NewsData["GetNews"] = {},
  ): CancelablePromise<NewsListResponse> {
    const { startDate, endDate } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/news/",
      query: {
        start_date: startDate,
        end_date: endDate,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get News By Id
   * @returns NewsItem Successful Response
   * @throws ApiError
   */
  public static getNewsById(
    data: NewsData["GetNewsById"],
  ): CancelablePromise<NewsItem> {
    const { newsId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/news/{news_id}",
      path: {
        news_id: newsId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get News Digest
   * @returns NewsSummary Successful Response
   * @throws ApiError
   */
  public static getNewsDigest(): CancelablePromise<NewsSummary> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/news-digest",
    });
  }
}

export class FanPollService {
  /**
   * List Polls
   * Get list of all polls
   * @returns PollListResponse Successful Response
   * @throws ApiError
   */
  public static listPolls(): CancelablePromise<PollListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/polls/",
    });
  }

  /**
   * Create Poll
   * @returns PollDetailResponse Successful Response
   * @throws ApiError
   */
  public static createPoll(
    data: FanPollData["CreatePoll"],
  ): CancelablePromise<PollDetailResponse> {
    const { requestBody } = data;
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/polls/",
      body: requestBody,
      mediaType: "application/json",
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Poll
   * Get a specific poll by ID
   * @returns PollItem Successful Response
   * @throws ApiError
   */
  public static getPoll(
    data: FanPollData["GetPoll"],
  ): CancelablePromise<PollItem> {
    const { pollId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/polls/{poll_id}",
      path: {
        poll_id: pollId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Delete Poll
   * Delete a poll
   * @returns Message Successful Response
   * @throws ApiError
   */
  public static deletePoll(
    data: FanPollData["DeletePoll"],
  ): CancelablePromise<Message> {
    const { pollId } = data;
    return __request(OpenAPI, {
      method: "DELETE",
      url: "/api/v1/polls/{poll_id}",
      path: {
        poll_id: pollId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Poll Options
   * Get all options for a given poll
   * @returns PollOptionItem Successful Response
   * @throws ApiError
   */
  public static getPollOptions(
    data: FanPollData["GetPollOptions"],
  ): CancelablePromise<Array<PollOptionItem>> {
    const { pollId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/polls/{poll_id}/options/",
      path: {
        poll_id: pollId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Vote Poll
   * Insert or update a vote for a poll option (last vote counts)
   * @returns PollVoteResponse Successful Response
   * @throws ApiError
   */
  public static votePoll(
    data: FanPollData["VotePoll"],
  ): CancelablePromise<PollVoteResponse> {
    const { pollId, userId, optionId } = data;
    return __request(OpenAPI, {
      method: "POST",
      url: "/api/v1/polls/{poll_id}/vote/",
      path: {
        poll_id: pollId,
      },
      query: {
        user_id: userId,
        option_id: optionId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Poll Results
   * Get vote counts for each option in a poll (only last vote per user counts)
   * @returns PollResultsResponse Successful Response
   * @throws ApiError
   */
  public static getPollResults(
    data: FanPollData["GetPollResults"],
  ): CancelablePromise<PollResultsResponse> {
    const { pollId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/polls/{poll_id}/results/",
      path: {
        poll_id: pollId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Poll Voters
   * Get all users who voted in a poll (with their chosen option)
   * @returns PollVoterListResponse Successful Response
   * @throws ApiError
   */
  public static getPollVoters(
    data: FanPollData["GetPollVoters"],
  ): CancelablePromise<PollVoterListResponse> {
    const { pollId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/polls/{poll_id}/voters/",
      path: {
        poll_id: pollId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Option Voters
   * Get all users who voted for a specific option in a poll
   * @returns OptionVoterListResponse Successful Response
   * @throws ApiError
   */
  public static getOptionVoters(
    data: FanPollData["GetOptionVoters"],
  ): CancelablePromise<OptionVoterListResponse> {
    const { pollId, optionId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/polls/{poll_id}/options/{option_id}/voters/",
      path: {
        poll_id: pollId,
        option_id: optionId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class SeasonsService {
  /**
   * Get Seasons
   * Get list of all seasons.
   * @returns SeasonListResponse Successful Response
   * @throws ApiError
   */
  public static getSeasons(): CancelablePromise<SeasonListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/seasons/",
    });
  }

  /**
   * Get Season By Id
   * Get specific season by ID.
   * @returns SeasonItem Successful Response
   * @throws ApiError
   */
  public static getSeasonById(
    data: SeasonsData["GetSeasonById"],
  ): CancelablePromise<SeasonItem> {
    const { seasonId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/seasons/{season_id}",
      path: {
        season_id: seasonId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class RalliesService {
  /**
   * Get Rally
   * Get list of rallies, optionally filter by date range.
   * @returns RallyListResponse Successful Response
   * @throws ApiError
   */
  public static getRally(
    data: RalliesData["GetRally"] = {},
  ): CancelablePromise<RallyListResponse> {
    const { startDate, endDate } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/",
      query: {
        start_date: startDate,
        end_date: endDate,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Rally By Id
   * Get a specific rally by ID.
   * @returns RallyItem Successful Response
   * @throws ApiError
   */
  public static getRallyById(
    data: RalliesData["GetRallyById"],
  ): CancelablePromise<RallyItem> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/{rally_id}",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Rallies By Season
   * Get rallies filtered by season_id.
   * @returns RallyListResponse Successful Response
   * @throws ApiError
   */
  public static getRalliesBySeason(
    data: RalliesData["GetRalliesBySeason"],
  ): CancelablePromise<RallyListResponse> {
    const { seasonId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/season/{season_id}",
      path: {
        season_id: seasonId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Active Rally
   * Get all active rally: status = active, running, in_progress
   * @returns RallyListResponse Successful Response
   * @throws ApiError
   */
  public static getActiveRally(): CancelablePromise<RallyListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/status/active",
    });
  }

  /**
   * Get Completed Rally
   * Get all completed rally: status = completed
   * @returns RallyListResponse Successful Response
   * @throws ApiError
   */
  public static getCompletedRally(): CancelablePromise<RallyListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/status/completed",
    });
  }

  /**
   * Get Upcoming Rally
   * Get all upcoming rally: status = upcoming, scheduled
   * @returns RallyListResponse Successful Response
   * @throws ApiError
   */
  public static getUpcomingRally(): CancelablePromise<RallyListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/status/upcoming",
    });
  }

  /**
   * Get Stages For Rally
   * Get all stages for a rally.
   * @returns StageListResponseWithRally Successful Response
   * @throws ApiError
   */
  public static getStagesForRally(
    data: RalliesData["GetStagesForRally"],
  ): CancelablePromise<StageListResponseWithRally> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/{rally_id}/stages",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Drivers For Rally
   * Get all unique drivers participating in a specific rally.
   * @returns DriverListResponse Successful Response
   * @throws ApiError
   */
  public static getDriversForRally(
    data: RalliesData["GetDriversForRally"],
  ): CancelablePromise<DriverListResponse> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/rally/{rally_id}/drivers",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class DriversService {
  /**
   * Get Drivers
   * Get list of drivers
   * @returns DriverListResponse Successful Response
   * @throws ApiError
   */
  public static getDrivers(): CancelablePromise<DriverListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/drivers/",
    });
  }

  /**
   * Get Driver By Id
   * Get driver by ID
   * @returns DriverItem Successful Response
   * @throws ApiError
   */
  public static getDriverById(
    data: DriversData["GetDriverById"],
  ): CancelablePromise<DriverItem> {
    const { driverId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/drivers/{driver_id}",
      path: {
        driver_id: driverId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Cars For Driver
   * Get all cars assigned to a driver
   * @returns CarListResponse Successful Response
   * @throws ApiError
   */
  public static getCarsForDriver(
    data: DriversData["GetCarsForDriver"],
  ): CancelablePromise<CarListResponse> {
    const { driverId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/drivers/{driver_id}/cars",
      path: {
        driver_id: driverId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Drivers By Rally
   * Get all unique drivers participating in a specific rally
   * @returns DriverListResponse Successful Response
   * @throws ApiError
   */
  public static getDriversByRally(
    data: DriversData["GetDriversByRally"],
  ): CancelablePromise<DriverListResponse> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/drivers/rally/{rally_id}",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Driver Analysis
   * Get driver overall analysis for a specific season
   * @returns DriverSeasonResponse Successful Response
   * @throws ApiError
   */
  public static getDriverAnalysis(
    data: DriversData["GetDriverAnalysis"],
  ): CancelablePromise<DriverSeasonResponse> {
    const { driverId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/analysis/driver/{driver_id}",
      path: {
        driver_id: driverId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Driver Rally Analysis
   * Get driver analysis for a specific rally in a season
   * @returns DriverRallyResponse Successful Response
   * @throws ApiError
   */
  public static getDriverRallyAnalysis(
    data: DriversData["GetDriverRallyAnalysis"],
  ): CancelablePromise<DriverRallyResponse> {
    const { driverId, rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/analysis/driver/{driver_id}/rally/{rally_id}",
      path: {
        driver_id: driverId,
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Driver Stage Analysis
   * Get driver analysis for a specific stage with ROI data
   * @returns DriverStageResponse Successful Response
   * @throws ApiError
   */
  public static getDriverStageAnalysis(
    data: DriversData["GetDriverStageAnalysis"],
  ): CancelablePromise<DriverStageResponse> {
    const { driverId, stageId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/analysis/driver/{driver_id}/stage/{stage_id}",
      path: {
        driver_id: driverId,
        stage_id: stageId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class CarsService {
  /**
   * Get Cars
   * Get all cars
   * @returns CarListResponse Successful Response
   * @throws ApiError
   */
  public static getCars(): CancelablePromise<CarListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/cars/",
    });
  }

  /**
   * Get Car By Id
   * Get car by ID
   * @returns CarItem Successful Response
   * @throws ApiError
   */
  public static getCarById(
    data: CarsData["GetCarById"],
  ): CancelablePromise<CarItem> {
    const { carId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/cars/{car_id}",
      path: {
        car_id: carId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Cars In Rally
   * Get all unique cars used in a specific rally
   * @returns CarListResponse Successful Response
   * @throws ApiError
   */
  public static getCarsInRally(
    data: CarsData["GetCarsInRally"],
  ): CancelablePromise<CarListResponse> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/cars/rally/{rally_id}",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Cars Per Stage In Rally
   * Get cars used in each stage of a rally.
   * Returns a list of {stage_id, stage_name, cars:[...]}.
   * Stages with no cars are included with empty 'cars'.
   * @returns StageWithCarsListResponse Successful Response
   * @throws ApiError
   */
  public static getCarsPerStageInRally(
    data: CarsData["GetCarsPerStageInRally"],
  ): CancelablePromise<StageWithCarsListResponse> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/cars/stages/rallies/{rally_id}",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Cars By Driver
   * Get all cars for a specific driver
   * @returns CarListResponse Successful Response
   * @throws ApiError
   */
  public static getCarsByDriver(
    data: CarsData["GetCarsByDriver"],
  ): CancelablePromise<CarListResponse> {
    const { driverId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/cars/driver/{driver_id}",
      path: {
        driver_id: driverId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class TelemetryService {
  /**
   * Get Telemetry
   * Get list of telemetry ids and name.
   * @returns TelemetryItems Successful Response
   * @throws ApiError
   */
  public static getTelemetry(): CancelablePromise<TelemetryItems> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/telemetry/",
    });
  }

  /**
   * Get Telemetry By Id
   * Retrieve telemetry data points for a specific telemetry_id.
   * Automatically downsamples to max_points (default 5000) if data exceeds that.
   * Always includes first and last data points.
   * @returns TelemetryDataPoint Successful Response
   * @throws ApiError
   */
  public static getTelemetryById(
    data: TelemetryData["GetTelemetryById"],
  ): CancelablePromise<Array<TelemetryDataPoint>> {
    const { telemetryId, limit, maxPoints = 5000 } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/telemetry/{telemetry_id}",
      path: {
        telemetry_id: telemetryId,
      },
      query: {
        limit,
        max_points: maxPoints,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Telemetry By Stage And Driver
   * Retrieve telemetry data points for a specific driver in a specific stage.
   * Automatically downsamples to max_points (default 5000) if data exceeds that.
   * Always includes first and last data points.
   * @returns TelemetryDataPoint Successful Response
   * @throws ApiError
   */
  public static getTelemetryByStageAndDriver(
    data: TelemetryData["GetTelemetryByStageAndDriver"],
  ): CancelablePromise<Array<TelemetryDataPoint>> {
    const { stageId, driverId, limit, maxPoints = 5000 } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/telemetry/stage/{stage_id}/driver/{driver_id}",
      path: {
        stage_id: stageId,
        driver_id: driverId,
      },
      query: {
        limit,
        max_points: maxPoints,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * @deprecated
   * Get Telemetries By Stage
   * Retrieve telemetry data points for all drivers in a specific stage.
   * Automatically downsamples each driver's data to max_points (default 5000) if data exceeds that.
   * Always includes first and last data points for each driver.
   * @returns StageTelemetryResponse Successful Response
   * @throws ApiError
   */
  public static getTelemetriesByStage(
    data: TelemetryData["GetTelemetriesByStage"],
  ): CancelablePromise<StageTelemetryResponse> {
    const { stageId, maxPoints = 5000 } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/telemetry/stage/{stage_id}",
      path: {
        stage_id: stageId,
      },
      query: {
        max_points: maxPoints,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}

export class StagesService {
  /**
   * Get Stages Id And Name
   * Get list of all stages
   * @returns StageBase Successful Response
   * @throws ApiError
   */
  public static getStagesIdAndName(): CancelablePromise<Array<StageBase>> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/stages/all",
    });
  }

  /**
   * Get Stages
   * Get list of all stages
   * @returns StageListResponse Successful Response
   * @throws ApiError
   */
  public static getStages(): CancelablePromise<StageListResponse> {
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/stages/",
    });
  }

  /**
   * Get Stage By Id
   * Get details of a stage by ID
   * @returns StageItem Successful Response
   * @throws ApiError
   */
  public static getStageById(
    data: StagesData["GetStageById"],
  ): CancelablePromise<StageItem> {
    const { stageId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/stages/{stage_id}",
      path: {
        stage_id: stageId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Stages By Rally
   * Get all stages belonging to a specific rally
   * @returns StageListResponse Successful Response
   * @throws ApiError
   */
  public static getStagesByRally(
    data: StagesData["GetStagesByRally"],
  ): CancelablePromise<StageListResponse> {
    const { rallyId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/stages/rally/{rally_id}",
      path: {
        rally_id: rallyId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Drivers In Stage
   * Get all drivers who participated in a stage
   * @returns DriverListResponse Successful Response
   * @throws ApiError
   */
  public static getDriversInStage(
    data: StagesData["GetDriversInStage"],
  ): CancelablePromise<DriverListResponse> {
    const { stageId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/stages/{stage_id}/drivers",
      path: {
        stage_id: stageId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }

  /**
   * Get Cars In Stage
   * Get all cars used in a stage
   * @returns CarListResponse Successful Response
   * @throws ApiError
   */
  public static getCarsInStage(
    data: StagesData["GetCarsInStage"],
  ): CancelablePromise<CarListResponse> {
    const { stageId } = data;
    return __request(OpenAPI, {
      method: "GET",
      url: "/api/v1/stages/{stage_id}/cars",
      path: {
        stage_id: stageId,
      },
      errors: {
        422: `Validation Error`,
      },
    });
  }
}
