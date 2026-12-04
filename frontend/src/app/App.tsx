import type { Component } from "solid-js";
import { A, Route, Router } from "@solidjs/router";

import { ApplicationListPage, CvPage } from "@/domain/application";
import { ProfilePage } from "@/domain/personal";
import { main, navigation, shell } from "@/app/shell.css";

const Shell: Component<{ children?: unknown }> = (props) => (
  <div class={shell}>
    <nav class={navigation}>
      <A href="/" end>
        Profil
      </A>
      <A href="/applications">Aplikacje</A>
    </nav>
    <main class={main}>{props.children as never}</main>
  </div>
);

export const App: Component = () => (
  <Router root={Shell}>
    <Route path="/" component={ProfilePage} />
    <Route path="/applications" component={ApplicationListPage} />
    <Route path="/cv/:applicationId" component={CvPage} />
  </Router>
);
